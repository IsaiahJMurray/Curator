from openai import OpenAI
import json

tools = [
    {
        "type": "function",
        "name": "user_input",
        "description": "Expose a prompt(s) to the user and wait for their input",
        "parameters": {
          "type": "object",
          "properties": {
              "questions": {
                  "type": "array",
                  "items": {
                      "type": "string"
                  },
                  "description": "A list of questions to ask the user",
              },
          },
          "required": ["questions"],
        }
    },
    {
        "type": "function",
        "name": "github_file_structure",
        "description": "Retrieve the file structure of a GitHub repository at a specified path",
        "parameters": {
          "type": "object",
          "properties": {
              "repo_name": {
                  "type": "string",
                  "description": "The name of the GitHub repository (e.g., 'repo', username is automatically included)"
              },
              "path": {
                  "type": "string",
                  "description": "The path within the repository to retrieve the file structure from. Use an empty string for the root."
              }
          },
          "required": ["repo_name"],
        }
    },
    {
        "type": "function",
        "name": "github_file_contents",
        "description": "Retrieve the contents of a specific file in a GitHub repository",
        "parameters": {
          "type": "object",
          "properties": {
              "repo_name": {
                  "type": "string",
                  "description": "The name of the GitHub repository (e.g., 'repo', username is automatically included)"
              },
              "file_path": {
                  "type": "string",
                  "description": "The path to the file within the repository"
              }
          },
          "required": ["repo_name", "file_path"],
        }
    },
    {
        "type": "function",
        "name": "complete_documentation",
        "description": "Generate a complete documentation file for the project based on gathered information. Call this when you have all the information you need.",
        "parameters": {
          "type": "object",
          "properties": {
              "project_code": {
                  "type": "string",
                  "description": "A brief code assigned to the project, inspired by Braun design code assignments it is two letters from the project name and two numbers"
              },
                "description": {
                    "type": "string",
                    "description": "A concise description of the project in one or two sentences"
                },
                "quality": {
                    "type": "integer",
                    "description": "An integer rating from 1 to 10 indicating the overall quality of the project"
                },
                "tags": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    },
                    "description": "A list of relevant tags or keywords associated with the project"
                }
          }
        }
    }
]

class OpenAIHandler:
    def __init__(self, api_key):
        self.api_key = api_key
        self.client = OpenAI(api_key=api_key)
        self.model = "gpt-4o"

    def create_thread(self):
        try:
            conversation = self.client.conversations.create(
                metadata={"topic": "project_documentation_generation"},
                items=[]
            )
        except Exception as e:
            print(f"Error creating conversation: {e}")
            return None
        
        return conversation.id
    
    def retrieve_conversation(self, thread_id):
        try:
            conversation = self.client.conversations.retrieve(id=thread_id)
        except Exception as e:
            print(f"Error retrieving conversation: {e}")
            return None
        
        return conversation

    def generate_response(self, thread_id, model=None, input_tools=None, input=""):
        if input_tools is None:
            input_tools = tools
        try:
            response = self.client.responses.create(conversation=thread_id, model=model or self.model, input=input, tools=input_tools)
            return response
        except Exception as e:
            print(f"Error generating response: {e}")
            return None
    
    def send_message(self, thread_id, message, role="user"):
        try:
            response = self.client.conversations.items.create(
                thread_id,
                items=[{
                    "type": "message",
                    "role": role,
                    "content": [{"type": "input_text", "text": message}]
                }]
            )
        except Exception as e:
            print(f"Error sending message: {e}")
            return None
        
        return response
        
    def get_response(self, thread_id, limit=10):
        try:
            messages = self.client.conversations.items.list(
                conversation_id=thread_id,
                limit=limit
            )
        except Exception as e:
            print(f"Error retrieving messages: {e}")
            return None
        
        if messages and len(messages.data) > 0:
            try:
                for message in messages.data:
                    print(f"Message ID: {message.id}, Role: {message.role}, Type: {message.type}")
                    if message.type == "message" and message.role == "assistant":
                        print(f"Assistant Message Content: {message.content}")
                        return message.content
                return None
            except Exception as e:
                print(f"Error accessing message content: {e}")
                return None
        return None
    
    def create_documentation_file(self, thread_id, model=None):
        response = self.generate_response(thread_id, model="gpt-5" or self.model, input_tools=[], input="You are tasked with creating a documentation file for a project. Please provide the content for the documentation file. You should output markdown formatted text. The documentation should be thorough and cover all aspects of the project. Format professionally, using sections, subsections, bullet points, code blocks, and tables as necessary. The document should be suitable for presentation as a portfolio piece, including an overview, features, setup instructions, usage guidelines, and any other relevant information. Additionally, prioritize high-quality writing, clarity, and organization throughout the document focusing on hierarchial detail. For software, pick apart the functions and scripts to a ganular level. Aim for a comprehensive and polished final output.")
        return response
    
    def summarize_image(self, image_url):
        prompt = f"Summarize the content of this image: {image_url}"
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
        except Exception as e:
            print(f"Error summarizing image: {e}")
            return None
        
        if response and 'choices' in response and len(response.choices) > 0:
            return response.choices[0].message['content']
        return None

