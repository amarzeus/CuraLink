import aiohttp
import asyncio
from typing import List, Dict, Optional
from datetime import datetime
import json
from app.core.config import settings

class ClinicalTrialsService:
    def __init__(self):
        self.base_url = "https://clinicaltrials.gov/api/query/full_studies"
        self.fields = [
            "NCTId",
            "BriefTitle", 
            "Condition",
            "InterventionName",
            "Phase",
            "OverallStatus",
            "StudyFirstPostDate",
            "PrimaryCompletionDate",
            "LeadSponsorName",
            "LocationFacility",
            "LocationCity",
            "LocationState",
            "LocationCountry",
            "CentralContactEMail"
        ]
    
    async def search_trials(
        self, 
        query: str = "", 
        conditions: List[str] = None,
        phase: str = None,
        status: str = None,
        max_results: int = 20
    ) -> List[Dict]:
        """Search clinical trials with various filters"""
        
        # Build query expression
        query_expr = self._build_query(query, conditions, phase, status)
        
        # Prepare API request
        params = {
            "expr": query_expr,
            "fmt": "json",
            "min_rnk": "1",
            "max_rnk": str(max_results),
            "fields": ",".join(self.fields)
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.base_url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._parse_trials_response(data)
                    else:
                        print(f"ClinicalTrials.gov API error: {response.status}")
                        return []
        except Exception as e:
            print(f"Error fetching clinical trials: {e}")
            return []
    
    def _build_query(
        self, 
        query: str = "", 
        conditions: List[str] = None,
        phase: str = None,
        status: str = None
    ) -> str:
        """Build ClinicalTrials.gov query expression"""
        expressions = []
        
        if query:
            expressions.append(query)
        
        if conditions:
            condition_expr = " OR ".join([f'"{cond}"[Condition]' for cond in conditions])
            expressions.append(f"({condition_expr})")
        
        if phase:
            expressions.append(f'"{phase}"[Phase]')
        
        if status:
            expressions.append(f'"{status}"[OverallStatus]')
        
        return " AND ".join(expressions) if expressions else "AREA[LocationCountry]United States"
    
    def _parse_trials_response(self, data: Dict) -> List[Dict]:
        """Parse ClinicalTrials.gov API response"""
        trials = []
        
        try:
            studies = data.get("FullStudiesResponse", {}).get("FullStudies", [])
            
            for study in studies:
                study_data = study.get("Study", {})
                protocol_section = study_data.get("ProtocolSection", {})
                identification_module = protocol_section.get("IdentificationModule", {})
                status_module = protocol_section.get("StatusModule", {})
                design_module = protocol_section.get("DesignModule", {})
                arms_interventions_module = protocol_section.get("ArmsInterventionsModule", {})
                contacts_locations_module = protocol_section.get("ContactsLocationsModule", {})
                
                # Extract basic information
                trial = {
                    "nct_id": identification_module.get("NCTId", ""),
                    "title": identification_module.get("BriefTitle", ""),
                    "phase": self._extract_phase(design_module),
                    "status": status_module.get("OverallStatus", ""),
                    "conditions": self._extract_conditions(protocol_section),
                    "interventions": self._extract_interventions(arms_interventions_module),
                    "sponsor": protocol_section.get("SponsorCollaboratorsModule", {}).get("LeadSponsor", {}).get("LeadSponsorName", ""),
                    "start_date": self._parse_date(status_module.get("StudyFirstPostDate", "")),
                    "completion_date": self._parse_date(status_module.get("PrimaryCompletionDateStruct", {}).get("PrimaryCompletionDate", "")),
                    "locations": self._extract_locations(contacts_locations_module),
                    "contact_email": self._extract_contact_email(contacts_locations_module)
                }
                
                trials.append(trial)
                
        except Exception as e:
            print(f"Error parsing trials response: {e}")
        
        return trials
    
    def _extract_phase(self, design_module: Dict) -> str:
        """Extract trial phase information"""
        phase_list = design_module.get("PhaseList", {}).get("Phase", [])
        return ", ".join(phase_list) if phase_list else "Not specified"
    
    def _extract_conditions(self, protocol_section: Dict) -> List[str]:
        """Extract medical conditions"""
        condition_module = protocol_section.get("ConditionsModule", {})
        conditions = condition_module.get("ConditionList", {}).get("Condition", [])
        return conditions if isinstance(conditions, list) else [conditions]
    
    def _extract_interventions(self, arms_interventions_module: Dict) -> List[str]:
        """Extract intervention information"""
        interventions = []
        arms = arms_interventions_module.get("ArmGroupList", {}).get("ArmGroup", [])
        
        for arm in arms:
            intervention_list = arm.get("InterventionList", {}).get("Intervention", [])
            for intervention in intervention_list:
                name = intervention.get("InterventionName", "")
                if name and name not in interventions:
                    interventions.append(name)
        
        return interventions
    
    def _extract_locations(self, contacts_locations_module: Dict) -> List[Dict]:
        """Extract location information"""
        locations = []
        location_list = contacts_locations_module.get("LocationList", {}).get("Location", [])
        
        for location in location_list:
            location_dict = {
                "facility": location.get("LocationFacility", ""),
                "city": location.get("LocationCity", ""),
                "state": location.get("LocationState", ""),
                "country": location.get("LocationCountry", "")
            }
            locations.append(location_dict)
        
        return locations
    
    def _extract_contact_email(self, contacts_locations_module: Dict) -> str:
        """Extract contact email"""
        central_contacts = contacts_locations_module.get("CentralContactList", {}).get("CentralContact", [])
        for contact in central_contacts:
            email = contact.get("CentralContactEMail", "")
            if email:
                return email
        return ""
    
    def _parse_date(self, date_str: str) -> Optional[str]:
        """Parse date string to datetime object"""
        if not date_str:
            return None
        
        try:
            # ClinicalTrials.gov dates are in "YYYY-MM-DD" format
            return datetime.strptime(date_str, "%Y-%m-%d").isoformat()
        except (ValueError, TypeError):
            return None
    
    async def get_trial_by_nct_id(self, nct_id: str) -> Optional[Dict]:
        """Get detailed information for a specific trial"""
        query_expr = f'"{nct_id}"[NCTId]'
        trials = await self.search_trials(query_expr, max_results=1)
        return trials[0] if trials else None
    
    async def get_similar_trials(self, reference_trial: Dict, max_results: int = 5) -> List[Dict]:
        """Find trials similar to a reference trial"""
        conditions = reference_trial.get("conditions", [])
        phase = reference_trial.get("phase", "")
        
        return await self.search_trials(
            conditions=conditions,
            phase=phase if phase != "Not specified" else None,
            max_results=max_results + 1  # +1 to exclude the reference trial
        )

# Global instance
clinical_trials_service = ClinicalTrialsService()
