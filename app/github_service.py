import os
import requests
from typing import List, Dict, Optional

class GitHubService:
    def __init__(self):
        self.token = os.environ.get('GITHUB_TOKEN')
        self.base_url = 'https://api.github.com'
        self.headers = {
            'Authorization': f'token {self.token}',
            'Accept': 'application/vnd.github.v3+json'
        }
        self._username = None
    
    def is_configured(self) -> bool:
        """Check if GitHub token is configured"""
        return bool(self.token)
    
    def get_username(self) -> str:
        """Get the authenticated user's username"""
        if self._username:
            return self._username
        
        if not self.is_configured():
            raise Exception('GitHub token not configured')
        
        try:
            response = requests.get(f'{self.base_url}/user', headers=self.headers)
            response.raise_for_status()
            self._username = response.json()['login']
            return self._username
        except requests.RequestException as e:
            raise Exception(f'Failed to fetch user information: {str(e)}')
    
    def get_repositories(self) -> List[Dict]:
        """Get list of user's repositories"""
        if not self.is_configured():
            raise Exception('GitHub token not configured')
        
        try:
            response = requests.get(
                f'{self.base_url}/user/repos',
                headers=self.headers,
                params={'per_page': 100, 'sort': 'updated'}
            )
            response.raise_for_status()
            
            repos = response.json()
            return [{
                'name': repo['name'],
                'full_name': repo['full_name'],
                'description': repo['description'],
                'updated_at': repo['updated_at'],
                'private': repo['private']
            } for repo in repos]
        except requests.RequestException as e:
            raise Exception(f'Failed to fetch repositories: {str(e)}')
    
    def get_repository_contents(self, repo_full_name: str, path: str = '') -> List[Dict]:
        """Get contents of a repository directory"""
        if not self.is_configured():
            raise Exception('GitHub token not configured')
        
        try:
            url = f'{self.base_url}/repos/{repo_full_name}/contents/{path}'
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            contents = response.json()
            if isinstance(contents, dict):
                # Single file
                contents = [contents]
            
            return [{
                'name': item['name'],
                'path': item['path'],
                'type': item['type'],
                'size': item.get('size', 0),
                'download_url': item.get('download_url')
            } for item in contents]
        except requests.RequestException as e:
            raise Exception(f'Failed to fetch repository contents: {str(e)}')
    
    def get_file_content(self, repo_full_name: str, file_path: str) -> str:
        """Get content of a specific file"""
        if not self.is_configured():
            raise Exception('GitHub token not configured')
        
        try:
            url = f'{self.base_url}/repos/{repo_full_name}/contents/{file_path}'
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            data = response.json()
            
            # Decode content from base64 (GitHub API returns content encoded in base64)
            if data.get('content'):
                import base64
                content = base64.b64decode(data['content']).decode('utf-8')
                return content
            # Fallback: if download_url is provided, fetch with authentication
            elif data.get('download_url'):
                content_response = requests.get(data['download_url'], headers=self.headers)
                content_response.raise_for_status()
                return content_response.text
            else:
                raise Exception('File content not available')
        except requests.RequestException as e:
            raise Exception(f'Failed to fetch file content: {str(e)}')
    
    def search_files(self, query: str, extension: Optional[str] = None) -> List[Dict]:
        """Search for files across user's repositories"""
        if not self.is_configured():
            raise Exception('GitHub token not configured')
        
        if not query or not query.strip():
            return []
        
        try:
            # Get authenticated username
            username = self.get_username()
            
            # Build search query
            search_query = f'{query} user:{username}'
            if extension:
                search_query += f' extension:{extension}'
            
            response = requests.get(
                f'{self.base_url}/search/code',
                headers=self.headers,
                params={'q': search_query, 'per_page': 50}
            )
            response.raise_for_status()
            
            results = response.json()
            return [{
                'name': item['name'],
                'path': item['path'],
                'repository': item['repository']['full_name'],
                'url': item['html_url']
            } for item in results.get('items', [])]
        except requests.RequestException as e:
            raise Exception(f'Failed to search files: {str(e)}')
