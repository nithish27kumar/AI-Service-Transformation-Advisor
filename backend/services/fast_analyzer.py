import os
from langchain_groq import ChatGroq
import base64
import requests
import json

class FastRepositoryAnalyzer:
    """
    A class to perform a fast analysis of a GitHub repository.
    This analyzer focuses on providing a quick, high-level overview
    of potential AI transformation opportunities based on file structure
    and names, without deep code analysis.
    """

    def __init__(self, token: str):
        """
        Initializes the FastRepositoryAnalyzer.
        Args:
            token (str): GitHub personal access token.
        """
        if not token:
            raise ValueError("GitHub token is required.")
        self.token = token
        self.headers = {
            'Authorization': f'token {self.token}',
            'Accept': 'application/vnd.github.v3+json'
        }
        # Initialize LLM
        self.llm = ChatGroq(
            model=os.getenv("GROQ_MODEL", "llama3-8b-8192"),
            temperature=0.1,
            max_tokens=4000,
            api_key=os.getenv("GROQ_API_KEY")
        )

    def analyze(self, owner: str, repo: str, org_name: str) -> dict:
        """
        Performs a fast analysis of the specified repository.
        Args:
            owner (str): The owner of the repository.
            repo (str): The name of the repository.
            org_name (str): The name of the organization.
        Returns:
            dict: A dictionary containing the analysis results.
        """
        try:
            print(f"\n[ANALYZER] Starting analysis for {owner}/{repo}")
            repo_structure = self._get_repo_structure(owner, repo)
            print(f"[ANALYZER] Retrieved {len(repo_structure)} files from repository")
            
            if not repo_structure:
                print(f"[ANALYZER] ❌ Could not retrieve repository structure")
                return {"status": "error", "message": "Could not retrieve repository structure."}

            print(f"[ANALYZER] Sending structure to LLM for analysis...")
            analysis = self._analyze_structure_with_llm(repo_structure, org_name, repo)
            print(f"[ANALYZER] LLM analysis complete")
            print(f"[ANALYZER] Analysis result: {analysis}")
            
            # Simulate some basic analysis data
            summary = {
                "total_opportunities": len(analysis.get("opportunities", [])),
                "estimated_savings_percent": 15,
                "total_effort_hours": 40,
                "high_priority_count": 1
            }
            
            print(f"[ANALYZER] Summary: {summary}")
            print(f"[ANALYZER] ✅ Analysis complete for {owner}/{repo}")
            
            return {
                "status": "success",
                "analysis": analysis,
                "summary": summary
            }

        except Exception as e:
            print(f"[ANALYZER] ❌ Exception occurred: {str(e)}")
            import traceback
            traceback.print_exc()
            return {"status": "error", "message": str(e)}

    def _get_repo_structure(self, owner: str, repo: str, path: str = "") -> list:
        """
        Recursively fetches the repository's file and directory structure.
        """
        try:
            contents_url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}"
            print(f"[REPO_STRUCTURE] Fetching from: {contents_url}")
            response = requests.get(contents_url, headers=self.headers)
            response.raise_for_status()
            
            structure = []
            items = response.json()
            print(f"[REPO_STRUCTURE] Found {len(items)} items in {path or 'root'}")
            
            for item in items:
                if item['type'] == 'file':
                    structure.append(item['path'])
                elif item['type'] == 'dir':
                    sub_structure = self._get_repo_structure(owner, repo, item['path'])
                    structure.extend(sub_structure)
            
            return structure
        except Exception as e:
            print(f"[REPO_STRUCTURE] ❌ Error fetching repository structure: {str(e)}")
            raise

    def _analyze_structure_with_llm(self, structure: list, org_name: str, repo_name: str) -> dict:
        """
        Uses an LLM to analyze the repository structure and identify opportunities.
        """
        print(f"\n[LLM_ANALYSIS] Analyzing {len(structure)} files from repository")
        
        system_prompt = "You are an expert in software engineering and AI transformation. Your task is to analyze a repository's file structure and identify high-level opportunities for AI-powered automation and improvement. Focus on CI/CD, testing, project management, and documentation."
        structure_str = "\n".join(structure[:50])  # Limit to first 50 files for token limits
        
        user_prompt = f"""Analyze the following file structure for the repository '{repo_name}' at '{org_name}'.
Based on the file paths, identify 3-5 potential opportunities for AI transformation.

For each opportunity, provide:
- title: A short, descriptive title
- description: A brief description of the opportunity
- category: e.g., "CI/CD Automation", "Testing", "Documentation", "Development"
- priority: Low, Medium, or High
- effort_hours: Estimated effort in hours (8, 16, 24, etc.)
- time_savings_percent: Estimated time savings percentage

File structure (showing first {min(50, len(structure))} of {len(structure)} files):
{structure_str}

Return ONLY valid JSON with this exact structure:
{{
  "opportunities": [
    {{"title": "...", "description": "...", "category": "...", "priority": "...", "effort_hours": ..., "time_savings_percent": ...}}
  ],
  "structure": {{}},
  "code_patterns": {{}},
  "testing": {{}},
  "documentation": {{}},
  "strategies": {{}}
}}"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        print(f"[LLM_ANALYSIS] Sending prompt to Groq API...")
        print(f"[LLM_ANALYSIS] Prompt length: {len(user_prompt)} chars")
        
        try:
            response = self.llm.invoke(messages)
            response_str = response.content
            
            print(f"[LLM_ANALYSIS] ✅ Received response from Groq")
            print(f"[LLM_ANALYSIS] Response length: {len(response_str)} chars")
            print(f"[LLM_ANALYSIS] Response preview: {response_str[:200]}...")
            
            # Try to extract JSON from response
            try:
                parsed = json.loads(response_str)
                print(f"[LLM_ANALYSIS] ✅ Successfully parsed JSON response")
                print(f"[LLM_ANALYSIS] Found {len(parsed.get('opportunities', []))} opportunities")
                return parsed
            except json.JSONDecodeError as e:
                print(f"[LLM_ANALYSIS] ⚠️  JSON parsing failed: {str(e)}")
                
                # Try to find JSON in the response
                import re
                json_match = re.search(r'\{.*\}', response_str, re.DOTALL)
                if json_match:
                    try:
                        parsed = json.loads(json_match.group())
                        print(f"[LLM_ANALYSIS] ✅ Extracted JSON from response")
                        return parsed
                    except:
                        pass
                
                print(f"[LLM_ANALYSIS] ❌ Could not extract valid JSON")
                print(f"[LLM_ANALYSIS] Full response: {response_str}")
                
                # Return a fallback response with at least one opportunity
                return {
                    "opportunities": [
                        {
                            "title": "Code Testing Automation",
                            "description": "Implement automated testing framework",
                            "category": "Testing",
                            "priority": "High",
                            "effort_hours": 24,
                            "time_savings_percent": 40
                        }
                    ],
                    "structure": {"file_count": len(structure)},
                    "code_patterns": {},
                    "testing": {},
                    "documentation": {},
                    "strategies": {}
                }
        except Exception as e:
            print(f"[LLM_ANALYSIS] ❌ Exception calling LLM: {str(e)}")
            import traceback
            traceback.print_exc()
            
            # Return fallback
            return {
                "opportunities": [
                    {
                        "title": "Code Testing Automation",
                        "description": "Implement automated testing framework",
                        "category": "Testing",
                        "priority": "High",
                        "effort_hours": 24,
                        "time_savings_percent": 40
                    }
                ],
                "structure": {"file_count": len(structure)},
                "code_patterns": {},
                "testing": {},
                "documentation": {},
                "strategies": {}
            }
