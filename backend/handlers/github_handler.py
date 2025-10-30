import github
from github import Github
import os
from dotenv import load_dotenv
class GithubHandler:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("GITHUB_TOKEN")
        auth = github.Auth.Token(self.api_key)
        self.client = Github(auth=auth)
        self.user = self.client.get_user()

    def get_user_info(self):
        return {
            "login": self.user.login,
            "id": self.user.id,
            "name": self.user.name,
            "email": self.user.email
        }

    def list_repositories(self):
        return [repo.name for repo in self.user.get_repos(affiliation="owner")]

    def _to_full_name(self, repo_name: str) -> str:
        """
        Convert 'repo' -> 'owner/repo' if needed. If 'owner/repo' is already provided, return as-is.
        """
        return repo_name if "/" in repo_name else f"{self.user.login}/{repo_name}"

    
    def get_repository(self, repo_name):
        try:
            repo = self.client.get_repo(self._to_full_name(repo_name))
            return repo
        except github.GithubException as e:
            print(f"Error retrieving repository: {e}")
            return None
        
    def get_file_contents(self, repo_name, file_path, max_chars: int = 8000):
        """Return decoded file contents. If the file is larger than max_chars, return a truncated
        version with a clear truncation notice appended.

        Args:
            repo_name: repository name or owner/repo
            file_path: path inside the repository
            max_chars: maximum number of characters to return (truncates if exceeded)
        """
        repo = self.get_repository(self._to_full_name(repo_name))
        if not repo:
            return None
        try:
            file_content = repo.get_contents(file_path)
            try:
                decoded = file_content.decoded_content.decode()
                if max_chars is not None and len(decoded) > max_chars:
                    truncated = decoded[:max_chars]
                    notice = (
                        f"\n\n---FILE TRUNCATED: returned first {max_chars} characters of {len(decoded)}---"
                    )
                    return truncated + notice
                return decoded
            except Exception as e:
                print(f"Error decoding file contents: {e}")
                return "File is binary or cannot be decoded."
        except github.GithubException as e:
            print(f"Error retrieving file contents: {e}")
            return None
        
    def get_file_structure(self, repo_name, path="", max_depth: int = 3, _current_depth: int = 0, as_text: bool = False, max_items: int = 500):
        """Return the file structure for a repo path.

        Params:
            repo_name: repository name or owner/repo
            path: path inside the repository
            max_depth: max recursion depth for directory traversal
            _current_depth: internal recursion counter
            as_text: if True, return a compact, depth-limited textual tree instead of JSON-like list
            max_items: maximum number of items to include in text output before truncating
        """
        print(f"Getting file structure for {repo_name} at path '{path}' (depth {_current_depth}/{max_depth})")
        repo = self.get_repository(repo_name)
        print(f"Repo: {repo}")
        if not repo:
            return None
        try:
            contents = repo.get_contents(path)
            file_structure = []
            for content in contents:
                file_info = {
                    "name": content.name,
                    "path": content.path,
                    "type": "dir" if content.type == "dir" else "file"
                }
                if content.type == "dir" and _current_depth < max_depth:
                    file_info["children"] = self.get_file_structure(repo_name, content.path, max_depth=max_depth, _current_depth=_current_depth+1, as_text=False, max_items=max_items)
                file_structure.append(file_info)

            if as_text:
                # Produce a compact textual representation limited by max_items
                lines = []
                count = 0

                def walk(nodes, depth=0):
                    nonlocal count
                    if not nodes or count >= max_items:
                        return
                    indent = "  " * depth
                    for n in nodes:
                        if count >= max_items:
                            break
                        if n.get("type") == "dir":
                            children = n.get("children") or []
                            lines.append(f"{indent}- {n.get('name')}/ ({len(children)} items)")
                            count += 1
                            if depth + 1 <= max_depth:
                                walk(children, depth + 1)
                        else:
                            lines.append(f"{indent}- {n.get('name')}")
                            count += 1

                walk(file_structure, 0)
                if count >= max_items:
                    lines.append(f"...truncated after {max_items} items")
                return "\n".join(lines) if lines else "(no files found)"

            return file_structure
        except github.GithubException as e:
            print(f"Error retrieving file structure: {e}")
            return None
        
if __name__ == "__main__":
    load_dotenv()
    gh = GithubHandler()
    print(gh.get_user_info())
    repos = gh.list_repositories()
    print(f"Repositories: {repos}")
    if repos:
        repo_name = repos[-1]
        print(f"File structure of {repo_name}:")
        file_structure = gh.get_file_structure(repo_name)
        print(file_structure)
        if file_structure:
            first_file = next((f for f in file_structure if f['type'] == 'file'), None)
            if first_file:
                file_contents = gh.get_file_contents(repo_name, first_file['path'])
                print(f"Contents of {first_file['path']}:\n{file_contents}")