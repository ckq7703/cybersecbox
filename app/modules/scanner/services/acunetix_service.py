import requests
import json
import uuid
import urllib3
from flask import current_app

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class AcunetixService:
    """Service để tương tác với Acunetix API"""
    
    def __init__(self):
        self.api_url = current_app.config.get('ACUNETIX_API_URL')
        self.api_key = current_app.config.get('ACUNETIX_API_KEY')
        self.headers = {
            "X-Auth": self.api_key,
            "Content-Type": "application/json"
        }
    
    def get_scanning_profiles(self):
        """Lấy danh sách scanning profiles"""
        try:
            url = f"{self.api_url}/api/v1/scanning_profiles"
            response = requests.get(url, headers=self.headers, verify=False, timeout=10)
            
            if response.status_code == 200:
                profiles_data = response.json()
                scanning_profiles = profiles_data.get('scanning_profiles', [])
                
                available_profiles = []
                for profile in scanning_profiles:
                    available_profiles.append({
                        'id': profile['profile_id'],
                        'name': profile['name'],
                        'description': profile.get('description', '')
                    })
                
                return {"success": True, "profiles": available_profiles}
            else:
                return {"success": False, "error": f"Status {response.status_code}"}
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def create_target(self, target_url, description):
        """Tạo target mới trên Acunetix"""
        try:
            target_data = {"address": target_url, "description": description}
            response = requests.post(
                f"{self.api_url}/api/v1/targets",
                headers=self.headers,
                data=json.dumps(target_data),
                verify=False,
                timeout=10
            )
            
            if response.status_code == 201:
                target = response.json()
                return {"success": True, "target_id": target['target_id']}
            else:
                return {"success": False, "error": "Cannot create target"}
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def create_scan(self, target_id, profile_id):
        """Khởi tạo scan mới"""
        try:
            scan_data = {
                "target_id": target_id,
                "profile_id": profile_id,
                "schedule": {"disable": False, "start_date": None, "time_sensitive": False}
            }
            
            response = requests.post(
                f"{self.api_url}/api/v1/scans",
                headers=self.headers,
                data=json.dumps(scan_data),
                verify=False,
                timeout=10
            )
            
            if response.status_code == 201:
                scan = response.json()
                return {"success": True, "scan_id": scan['scan_id']}
            else:
                return {"success": False, "error": "Cannot create scan"}
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_scan_info(self, scan_id):
        """Lấy thông tin cơ bản của scan"""
        try:
            response = requests.get(
                f"{self.api_url}/api/v1/scans/{scan_id}",
                headers=self.headers,
                verify=False,
                timeout=10
            )
            
            if response.status_code == 200:
                return {"success": True, "data": response.json()}
            else:
                return {"success": False, "error": f"Status {response.status_code}"}
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_scan_results(self, scan_id):
        """Lấy danh sách results của scan"""
        try:
            response = requests.get(
                f"{self.api_url}/api/v1/scans/{scan_id}/results",
                headers=self.headers,
                verify=False,
                timeout=10
            )
            
            if response.status_code == 200:
                results_data = response.json()
                results_list = results_data.get('results', [])
                
                if results_list and len(results_list) > 0:
                    return {"success": True, "result_id": results_list[0]['result_id']}
                else:
                    return {"success": False, "error": "No results found"}
            else:
                return {"success": False, "error": f"Status {response.status_code}"}
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_scan_statistics(self, scan_id, result_id):
        """Lấy thống kê chi tiết của scan"""
        try:
            response = requests.get(
                f"{self.api_url}/api/v1/scans/{scan_id}/results/{result_id}/statistics",
                headers=self.headers,
                verify=False,
                timeout=10
            )
            
            if response.status_code == 200:
                stats_data = response.json()
                
                # Lấy progress từ scanning_app.wvs.main
                scanning_app = stats_data.get('scanning_app', {})
                wvs = scanning_app.get('wvs', {})
                main = wvs.get('main', {})
                
                progress = main.get('progress', 0)
                status = main.get('status', 'unknown')
                web_scan_status = main.get('web_scan_status', {})
                
                return {
                    "success": True,
                    "progress": progress,
                    "status": status,
                    "locations": web_scan_status.get('locations', 0),
                    "request_count": web_scan_status.get('request_count', 0),
                    "avg_response_time": web_scan_status.get('avg_response_time', 0)
                }
            else:
                return {"success": False, "error": f"Status {response.status_code}"}
        
        except Exception as e:
            return {"success": False, "error": str(e)}
