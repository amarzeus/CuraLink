"""
Real-time WebSocket Service for CuraLink
Live collaboration, notifications, and updates
"""

import asyncio
import json
import logging
from typing import Dict, List, Optional, Any, Set
from datetime import datetime
from enum import Enum
import uuid

import socketio
from fastapi import WebSocketDisconnect

from app.core.config import settings
from app.services.cache_service import cache_service

logger = logging.getLogger(__name__)

class EventType(Enum):
    """Real-time event types"""
    USER_CONNECTED = "user_connected"
    USER_DISCONNECTED = "user_disconnected"
    MESSAGE_SENT = "message_sent"
    COLLABORATION_UPDATE = "collaboration_update"
    NOTIFICATION = "notification"
    MEDICAL_DATA_UPDATE = "medical_data_update"
    RESEARCH_UPDATE = "research_update"
    TRIAL_STATUS_UPDATE = "trial_status_update"
    EXPERT_ONLINE = "expert_online"
    EXPERT_OFFLINE = "expert_offline"

class RoomType(Enum):
    """Room types for different collaboration spaces"""
    PRIVATE_CHAT = "private_chat"
    RESEARCH_COLLABORATION = "research_collaboration"
    PATIENT_FORUM = "patient_forum"
    CLINICAL_TRIAL = "clinical_trial"
    EXPERT_CONSULTATION = "expert_consultation"

class RealtimeEvent:
    """Real-time event structure"""
    
    def __init__(
        self,
        event_type: EventType,
        data: Dict[str, Any],
        user_id: Optional[str] = None,
        room_id: Optional[str] = None,
        timestamp: Optional[datetime] = None
    ):
        self.id = str(uuid.uuid4())
        self.event_type = event_type
        self.data = data
        self.user_id = user_id
        self.room_id = room_id
        self.timestamp = timestamp or datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary"""
        return {
            'id': self.id,
            'event_type': self.event_type.value,
            'data': self.data,
            'user_id': self.user_id,
            'room_id': self.room_id,
            'timestamp': self.timestamp.isoformat()
        }

class RealtimeService:
    """
    Advanced real-time service with Socket.IO
    """
    
    def __init__(self):
        # Create Socket.IO server
        self.sio = socketio.AsyncServer(
            async_mode='asgi',
            cors_allowed_origins=settings.CORS_ORIGINS,
            logger=settings.DEBUG,
            engineio_logger=settings.DEBUG
        )
        
        # Connected users
        self.connected_users: Dict[str, Dict[str, Any]] = {}
        self.user_sids: Dict[str, str] = {}  # user_id -> sid
        self.sid_users: Dict[str, str] = {}  # sid -> user_id
        
        # Room management
        self.rooms: Dict[str, Dict[str, Any]] = {}
        self.user_rooms: Dict[str, Set[str]] = {}  # user_id -> set of room_ids
        self.room_users: Dict[str, Set[str]] = {}  # room_id -> set of user_ids
        
        # Event handlers
        self._setup_event_handlers()
        
        # Statistics
        self.stats = {
            'total_connections': 0,
            'active_connections': 0,
            'messages_sent': 0,
            'rooms_created': 0,
            'errors': 0
        }
    
    def _setup_event_handlers(self):
        """Setup Socket.IO event handlers"""
        
        @self.sio.event
        async def connect(sid, environ):
            """Handle client connection"""
            try:
                self.stats['total_connections'] += 1
                self.stats['active_connections'] += 1
                
                logger.info(f"Client connected: {sid}")
                
                # Send welcome message
                await self.sio.emit(
                    'connected',
                    {
                        'message': 'Connected to CuraLink real-time service',
                        'sid': sid,
                        'timestamp': datetime.utcnow().isoformat()
                    },
                    room=sid
                )
                
            except Exception as e:
                self.stats['errors'] += 1
                logger.error(f"Connection error for {sid}: {e}")
        
        @self.sio.event
        async def disconnect(sid):
            """Handle client disconnection"""
            try:
                user_id = self.sid_users.get(sid)
                
                if user_id:
                    await self._handle_user_disconnect(user_id, sid)
                
                self.stats['active_connections'] -= 1
                logger.info(f"Client disconnected: {sid}")
                
            except Exception as e:
                self.stats['errors'] += 1
                logger.error(f"Disconnection error for {sid}: {e}")
        
        @self.sio.event
        async def authenticate(sid, data):
            """Handle user authentication"""
            try:
                user_id = data.get('user_id')
                token = data.get('token')
                user_type = data.get('user_type')  # 'patient' or 'researcher'
                
                if not user_id or not token:
                    await self.sio.emit('authentication_error', {'error': 'Missing credentials'}, room=sid)
                    return
                
                # Validate token (this would integrate with your auth service)
                # For now, we'll accept any valid-looking token
                if len(token) < 10:
                    await self.sio.emit('authentication_error', {'error': 'Invalid token'}, room=sid)
                    return
                
                # Register user
                await self._register_user(sid, user_id, user_type, data)
                
                logger.info(f"User authenticated: {user_id} ({user_type})")
                
            except Exception as e:
                self.stats['errors'] += 1
                logger.error(f"Authentication error for {sid}: {e}")
                await self.sio.emit('authentication_error', {'error': 'Authentication failed'}, room=sid)
        
        @self.sio.event
        async def join_room(sid, data):
            """Handle room join requests"""
            try:
                user_id = self.sid_users.get(sid)
                if not user_id:
                    await self.sio.emit('error', {'message': 'Not authenticated'}, room=sid)
                    return
                
                room_id = data.get('room_id')
                room_type = data.get('room_type')
                
                if not room_id:
                    await self.sio.emit('error', {'message': 'Room ID required'}, room=sid)
                    return
                
                await self._join_room(sid, user_id, room_id, room_type)
                
            except Exception as e:
                self.stats['errors'] += 1
                logger.error(f"Join room error for {sid}: {e}")
        
        @self.sio.event
        async def leave_room(sid, data):
            """Handle room leave requests"""
            try:
                user_id = self.sid_users.get(sid)
                if not user_id:
                    return
                
                room_id = data.get('room_id')
                if room_id:
                    await self._leave_room(sid, user_id, room_id)
                
            except Exception as e:
                self.stats['errors'] += 1
                logger.error(f"Leave room error for {sid}: {e}")
        
        @self.sio.event
        async def send_message(sid, data):
            """Handle message sending"""
            try:
                user_id = self.sid_users.get(sid)
                if not user_id:
                    await self.sio.emit('error', {'message': 'Not authenticated'}, room=sid)
                    return
                
                room_id = data.get('room_id')
                message = data.get('message')
                message_type = data.get('message_type', 'text')
                
                if not message:
                    await self.sio.emit('error', {'message': 'Message content required'}, room=sid)
                    return
                
                await self._handle_message(sid, user_id, room_id, message, message_type)
                
            except Exception as e:
                self.stats['errors'] += 1
                logger.error(f"Send message error for {sid}: {e}")
        
        @self.sio.event
        async def typing_start(sid, data):
            """Handle typing indicators"""
            try:
                user_id = self.sid_users.get(sid)
                if not user_id:
                    return
                
                room_id = data.get('room_id')
                if room_id:
                    await self._broadcast_typing(user_id, room_id, True)
                
            except Exception as e:
                logger.error(f"Typing start error for {sid}: {e}")
        
        @self.sio.event
        async def typing_stop(sid, data):
            """Handle typing indicators"""
            try:
                user_id = self.sid_users.get(sid)
                if not user_id:
                    return
                
                room_id = data.get('room_id')
                if room_id:
                    await self._broadcast_typing(user_id, room_id, False)
                
            except Exception as e:
                logger.error(f"Typing stop error for {sid}: {e}")
    
    async def _register_user(self, sid: str, user_id: str, user_type: str, data: Dict[str, Any]):
        """Register authenticated user"""
        # Update user mappings
        self.user_sids[user_id] = sid
        self.sid_users[sid] = user_id
        
        # Store user info
        self.connected_users[user_id] = {
            'user_id': user_id,
            'user_type': user_type,
            'sid': sid,
            'connected_at': datetime.utcnow(),
            'profile': data.get('profile', {}),
            'status': 'online'
        }
        
        # Join user to their personal room
        personal_room = f"user_{user_id}"
        await self.sio.enter_room(sid, personal_room)
        
        # Send authentication success
        await self.sio.emit(
            'authenticated',
            {
                'user_id': user_id,
                'personal_room': personal_room,
                'timestamp': datetime.utcnow().isoformat()
            },
            room=sid
        )
        
        # Broadcast user online status
        event = RealtimeEvent(
            EventType.USER_CONNECTED,
            {
                'user_id': user_id,
                'user_type': user_type,
                'profile': data.get('profile', {})
            },
            user_id=user_id
        )
        
        await self._broadcast_event(event)
        
        # Cache user status
        await cache_service.set(f"user_status:{user_id}", 'online', ttl=300)
    
    async def _handle_user_disconnect(self, user_id: str, sid: str):
        """Handle user disconnection"""
        # Remove from mappings
        self.user_sids.pop(user_id, None)
        self.sid_users.pop(sid, None)
        
        # Remove from all rooms
        user_rooms = self.user_rooms.get(user_id, set())
        for room_id in user_rooms:
            await self._leave_room(sid, user_id, room_id)
        
        # Remove user info
        user_info = self.connected_users.pop(user_id, {})
        
        # Broadcast user offline status
        if user_info:
            event = RealtimeEvent(
                EventType.USER_DISCONNECTED,
                {
                    'user_id': user_id,
                    'user_type': user_info.get('user_type'),
                    'last_seen': datetime.utcnow().isoformat()
                },
                user_id=user_id
            )
            
            await self._broadcast_event(event)
        
        # Cache user offline status
        await cache_service.set(f"user_status:{user_id}", 'offline', ttl=300)
    
    async def _join_room(self, sid: str, user_id: str, room_id: str, room_type: str):
        """Add user to room"""
        # Create room if it doesn't exist
        if room_id not in self.rooms:
            self.rooms[room_id] = {
                'room_id': room_id,
                'room_type': room_type,
                'created_at': datetime.utcnow(),
                'created_by': user_id,
                'member_count': 0
            }
            self.stats['rooms_created'] += 1
        
        # Add user to room
        await self.sio.enter_room(sid, room_id)
        
        # Update room membership
        if user_id not in self.user_rooms:
            self.user_rooms[user_id] = set()
        self.user_rooms[user_id].add(room_id)
        
        if room_id not in self.room_users:
            self.room_users[room_id] = set()
        self.room_users[room_id].add(user_id)
        
        # Update room stats
        self.rooms[room_id]['member_count'] = len(self.room_users[room_id])
        
        # Notify room members
        user_info = self.connected_users.get(user_id, {})
        await self.sio.emit(
            'user_joined_room',
            {
                'room_id': room_id,
                'user_id': user_id,
                'user_info': user_info,
                'member_count': len(self.room_users[room_id])
            },
            room=room_id
        )
        
        # Send room info to user
        await self.sio.emit(
            'room_joined',
            {
                'room_id': room_id,
                'room_type': room_type,
                'member_count': len(self.room_users[room_id]),
                'timestamp': datetime.utcnow().isoformat()
            },
            room=sid
        )
    
    async def _leave_room(self, sid: str, user_id: str, room_id: str):
        """Remove user from room"""
        # Remove user from room
        await self.sio.leave_room(sid, room_id)
        
        # Update room membership
        if user_id in self.user_rooms:
            self.user_rooms[user_id].discard(room_id)
        
        if room_id in self.room_users:
            self.room_users[room_id].discard(user_id)
            self.rooms[room_id]['member_count'] = len(self.room_users[room_id])
        
        # Notify room members
        await self.sio.emit(
            'user_left_room',
            {
                'room_id': room_id,
                'user_id': user_id,
                'member_count': len(self.room_users.get(room_id, set()))
            },
            room=room_id
        )
        
        # Clean up empty rooms
        if room_id in self.room_users and not self.room_users[room_id]:
            del self.room_users[room_id]
            del self.rooms[room_id]
    
    async def _handle_message(self, sid: str, user_id: str, room_id: str, message: str, message_type: str):
        """Handle message in room"""
        user_info = self.connected_users.get(user_id, {})
        
        # Create message object
        message_data = {
            'id': str(uuid.uuid4()),
            'room_id': room_id,
            'user_id': user_id,
            'user_info': user_info,
            'message': message,
            'message_type': message_type,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # Broadcast to room
        if room_id:
            await self.sio.emit('message_received', message_data, room=room_id)
        else:
            # Send to personal room if no specific room
            personal_room = f"user_{user_id}"
            await self.sio.emit('message_received', message_data, room=personal_room)
        
        # Create event for tracking
        event = RealtimeEvent(
            EventType.MESSAGE_SENT,
            message_data,
            user_id=user_id,
            room_id=room_id
        )
        
        await self._broadcast_event(event)
        self.stats['messages_sent'] += 1
        
        # Cache recent messages
        await self._cache_message(room_id, message_data)
    
    async def _broadcast_typing(self, user_id: str, room_id: str, is_typing: bool):
        """Broadcast typing indicator"""
        user_info = self.connected_users.get(user_id, {})
        
        await self.sio.emit(
            'typing_indicator',
            {
                'user_id': user_id,
                'user_info': user_info,
                'room_id': room_id,
                'is_typing': is_typing,
                'timestamp': datetime.utcnow().isoformat()
            },
            room=room_id,
            skip_sid=self.user_sids.get(user_id)
        )
    
    async def _broadcast_event(self, event: RealtimeEvent):
        """Broadcast event to relevant channels"""
        # Cache event
        await cache_service.publish('user_updates', event.to_dict())
        
        # Send to admin/monitoring room
        await self.sio.emit('system_event', event.to_dict(), room='admin')
    
    async def _cache_message(self, room_id: str, message_data: Dict[str, Any]):
        """Cache recent messages for history"""
        if not room_id:
            return
        
        cache_key = f"room_messages:{room_id}"
        
        # Get existing messages
        messages = await cache_service.get(cache_key, [])
        
        # Add new message
        messages.append(message_data)
        
        # Keep only last 50 messages
        if len(messages) > 50:
            messages = messages[-50:]
        
        # Cache for 1 hour
        await cache_service.set(cache_key, messages, ttl=3600)
    
    # Public API methods
    async def send_notification(self, user_id: str, notification: Dict[str, Any]):
        """Send notification to specific user"""
        if user_id in self.user_sids:
            sid = self.user_sids[user_id]
            
            notification_data = {
                'id': str(uuid.uuid4()),
                'user_id': user_id,
                'notification': notification,
                'timestamp': datetime.utcnow().isoformat()
            }
            
            await self.sio.emit('notification', notification_data, room=sid)
            
            # Create event
            event = RealtimeEvent(
                EventType.NOTIFICATION,
                notification_data,
                user_id=user_id
            )
            
            await self._broadcast_event(event)
    
    async def broadcast_to_room(self, room_id: str, event_type: str, data: Dict[str, Any]):
        """Broadcast event to specific room"""
        await self.sio.emit(event_type, data, room=room_id)
    
    async def broadcast_to_user_type(self, user_type: str, event_type: str, data: Dict[str, Any]):
        """Broadcast to all users of specific type"""
        for user_id, user_info in self.connected_users.items():
            if user_info.get('user_type') == user_type:
                sid = user_info['sid']
                await self.sio.emit(event_type, data, room=sid)
    
    async def get_room_users(self, room_id: str) -> List[Dict[str, Any]]:
        """Get list of users in room"""
        user_ids = self.room_users.get(room_id, set())
        return [self.connected_users.get(uid, {}) for uid in user_ids]
    
    async def get_user_rooms(self, user_id: str) -> List[Dict[str, Any]]:
        """Get list of rooms user is in"""
        room_ids = self.user_rooms.get(user_id, set())
        return [self.rooms.get(rid, {}) for rid in room_ids]
    
    async def get_online_users(self, user_type: str = None) -> List[Dict[str, Any]]:
        """Get list of online users"""
        users = []
        for user_info in self.connected_users.values():
            if user_type is None or user_info.get('user_type') == user_type:
                users.append(user_info)
        return users
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get service statistics"""
        return {
            'stats': self.stats.copy(),
            'connected_users': len(self.connected_users),
            'active_rooms': len(self.rooms),
            'total_room_memberships': sum(len(rooms) for rooms in self.user_rooms.values())
        }
    
    def get_app(self):
        """Get ASGI app for FastAPI integration"""
        return self.sio.asgi

# Global real-time service instance
realtime_service = RealtimeService()
