from handlers.openai_handler import OpenAIHandler
from handlers.project import Project, ProjectFlavor
from handlers.github_handler import GithubHandler
from handlers.storage_handler import StorageHandler
import os
import json
from dotenv import load_dotenv
class Curator():
    def __init__(self):
        load_dotenv()
        self.openai_handler = OpenAIHandler(api_key=os.getenv("OPENAI_API_KEY"))
        self.github_handler = GithubHandler(api_key=os.getenv("GITHUB_TOKEN"))
        self.storage_handler = StorageHandler()
        self.projects = [] 
        self.documenting = False

    def create_project(self, name, repos=[]):
        project = Project(name=name, repos=repos, thread=self.openai_handler.create_thread())
        self.projects.append(project)
        return project
    
    def get_project_by_name(self, name):
        for project in self.projects:
            if project.name == name:
                return project
        if project_id := self.storage_handler.get_id_from_project_name_sql(name):
            project = self.get_project_by_id(project_id)
            self.projects.append(project)
            return project
        return None
    
    def get_project_by_id(self, id):
        for project in self.projects:
            if project.id == id:
                return project
        if project := self.storage_handler.load_project_metadata_sql(id):
            self.projects.append(project)
            return project
        return None
    
    def user_input(self, message):
        return input(message)

    def recursively_investigate(self, project: Project, model=None, input=None):
        if input is None:
            input = [{
                    "type": "message",
                    "role": "system",
                    "content": [{"type": "input_text", "text": f"Document the project named {project.name}. You can ask the user for more information if needed. The associated repos are {project.repos}. The github username is IsaiahJMurray, the project name is unknown. Use the tools available to you to gather information about the project and generate a complete and extremely detailed documentation file for a portfolio website. if you cannot access certain files, present questions to the user via the user_input tool. Make sure to speak from the perspective of the user, if there are things you dont understand, ask the user for clarification or dont mention it in the documentation. If there are mistakes, add them to next steps or ignore them. do NOT include anything adressed to the user/referencing an ai request, for instance 'As an AI language model...','Include your preferred license (e.g., MIT) at the repository root. If not yet licensed, define usage terms before distributing assets and logs.', ' If youd like I can...'"}]
                }]
        response = self.openai_handler.generate_response(thread_id=project.thread, model=model, input=input)
        input = []
        tool_calls = False
        for item in response.output:
            if item.type == "function_call":
                tool_calls = True
                args = json.loads(item.arguments)
                if item.name == "user_input":
                    questions = args.get("questions", "[]")
                    answers = []
                    for question in questions:
                        answer = self.user_input(question + "\n> ")
                        answers.append(answer)
                    input.append({
                        "type": "function_call_output",
                        "call_id" : item.call_id,
                        "output": json.dumps(answers) if answers else "No answers provided."
                    })
                elif item.name == "github_file_structure":
                    repo_name = args.get("repo_name", "")
                    path = args.get("path", "")
                    print("Getting file structure for repo " + repo_name + " at path " + path)
                    # Request a lightweight textual summary of the tree to avoid sending dense JSON to the model
                    file_structure_summary = self.github_handler.get_file_structure(repo_name=repo_name, path=path, max_depth=100, as_text=True, max_items=300)
                    if file_structure_summary:
                        output_payload = file_structure_summary
                    else:
                        output_payload = "Repository not found or could not retrieve file structure."
                    input.append({
                        "type": "function_call_output",
                        "call_id" : item.call_id,
                        "output": output_payload
                    })
                    print(f"File structure summary: {file_structure_summary}")
                elif item.name == "github_file_contents":
                    repo_name = args.get("repo_name", "")
                    file_path = args.get("file_path", "")
                    print("Getting file contents for " + file_path + " in repo " + repo_name)
                    # Limit file size to avoid exceeding model context window. Truncate long files.
                    file_contents = self.github_handler.get_file_contents(repo_name=repo_name, file_path=file_path, max_chars=8000)
                    input.append({
                        "type": "function_call_output",
                        "call_id" : item.call_id,
                        "output": file_contents if file_contents else "File not found or could not be retrieved."
                    })
                elif item.name == "complete_documentation":
                    print("Completing documentation...")
                    input.append({
                        "type": "function_call_output",
                        "call_id" : item.call_id,
                        "output": "Completing documentation... respond to this with a 'confirmed' text."
                    })
                    self.openai_handler.generate_response(thread_id=project.thread, model=model, input=input)
                    return project.complete_documentation(flavor=ProjectFlavor(
                        description=args.get("description", None),
                        project_code=args.get("project_code", None),
                        quality=args.get("quality", None),
                        tags=args.get("tags", [])
                    ), openai_handler=self.openai_handler)
        if tool_calls:
            print(f"Tool calls made, continuing investigation...")
            print(f"Input for next call: {input} \n")
            return self.recursively_investigate(project=project, model=model, input=input)
        else:
            text = response.output[0]
            print(f"Response: {text}")
            return self.recursively_investigate(project=project, model=model, input=[{
                    "type": "message",
                    "role": "user",
                    "content": [{"type": "input_text", "text": self.user_input(text)}]
            }])

    def document_project(self, project : Project, model=None):
        if not project.thread:
            print("Project does not have a valid thread.")
            return None
        self.documenting = True
        documentation = self.recursively_investigate(project=project, model=model)
        self.documenting = False
        return documentation