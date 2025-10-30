import uuid
import os
import json

class ProjectFlavor:
    def __init__(self, description=None, project_code=None, quality=None, tags=[]):
        self.description = description
        self.project_code = project_code
        self.quality = quality
        self.tags = tags
    
    def load_from_dict(self, data):
        self.description = data.get("description", None)
        self.project_code = data.get("project_code", None)
        self.quality = data.get("quality", None)
        self.tags = data.get("tags", [])

    def to_dict(self):
        return {
            "description": self.description,
            "project_code": self.project_code,
            "quality": self.quality,
            "tags": self.tags
        }

class Project:
    def __init__(self, name, thread=None, repos=[]):
        self.name = name
        self.formatted_name = self.name.lower().replace(" ", "_")
        self.id = str(uuid.uuid4())
        self.thread = thread
        self.repos = repos
        self.flavor : ProjectFlavor = ProjectFlavor()
        self.documentation_file_path = None
        self.check_for_duplicates()

    def load_from_dict(self, data):
        try:
            self.name = data.get("name", self.name)
            self.id = data.get("id", self.id)
            self.formatted_name = self.name.lower().replace(" ", "_")
            self.thread = data.get("thread", self.thread)
            self.repos = data.get("repos", self.repos)
            self.flavor.load_from_dict(data.get("flavor", {}))
            self.documentation_file_path = data.get("documentation_file_path", None)
            self.check_for_duplicates()
            return self
        except Exception as e:
            print(f"Error loading project from dict: {e}")
            return None

    def load_from_sql(self, data):
        try:
            self.name = data.get("name", self.name)
            self.id = data.get("id", self.id)
            self.formatted_name = self.name.lower().replace(" ", "_")
            self.thread = data.get("thread", self.thread)
            self.repos = data.get("repos", self.repos)
            self.flavor.load_from_dict({
                "description": data.get("description", None),
                "project_code": data.get("project_code", None),
                "quality": data.get("quality", None),
                "tags": json.loads(data.get("tags", "[]"))
            })
            self.documentation_file_path = data.get("documentation_file_path", None)
            self.check_for_duplicates()
            return self
        except Exception as e:
            print(f"Error loading project from SQL: {e}")
            return None

    def check_for_duplicates(self, error=True):
        existing_projects = []
        for project in existing_projects:
            if project.name == self.name and project.id != self.id:
                if error:
                    raise ValueError(f"Project with name {self.name} already exists.")
                else:
                    print(f"Warning: Project with name {self.name} already exists.")
                return True
        return False

    def to_dict(self):
        return {
            "name": self.name,
            "id": self.id,
            "thread": self.thread,
            "repos": self.repos,
            "flavor": self.flavor.to_dict(),
            "documentation_file_path": self.documentation_file_path
        }
    
    def save_to_file(self, file):
        with open(os.path.join(os.getcwd(), f"documentation/{self.formatted_name}_documentation.md"), "w", encoding="utf-8") as f:
            f.write(file)
        self.documentation_file_path = f"documentation/{self.formatted_name}_documentation.md"

    def save_project(self):
        with open(os.path.join(os.getcwd(), f"projects/{self.formatted_name}.json"), "w", encoding="utf-8") as f:
            f.write(json.dumps(self.to_dict(), indent=4))

    def complete_documentation(self, flavor: ProjectFlavor, openai_handler=None):
        if not self.thread:
            print("Project does not have a valid thread.")
            return None
        self.flavor = flavor
        response = openai_handler.create_documentation_file(thread_id=self.thread)
        response_text = openai_handler.get_response(thread_id=self.thread)[0].text
        print(f"Documentation Response: {response_text}")

        return response_text