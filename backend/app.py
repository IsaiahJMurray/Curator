from curator import Curator
from handlers.storage_handler import StorageHandler
from handlers.github_handler import GithubHandler
import argparse
import flask

app = flask.Flask(__name__)
curator = Curator()
storage_handler = StorageHandler()
github_handler = GithubHandler()

@app.route('/create_project', methods=['POST'])
def create_project():
    data = flask.request.json
    name = data.get('name')
    repos = data.get('repos', [])
    project = curator.create_project(name, repos)
    return flask.jsonify(project.to_dict()), 201

@app.route('/get_project/<string:name>', methods=['GET'])
def get_project(name):
    project = curator.get_project_by_name(name)
    if project:
        return flask.jsonify(project.to_dict()), 200
    else:
        return flask.jsonify({"error": "Project not found"}), 404

@app.route('/get_project_by_id/<string:id>', methods=['GET'])
def get_project_by_id(id):
    project = curator.get_project_by_id(id)
    if project:
        return flask.jsonify(project.to_dict()), 200
    else:
        return flask.jsonify({"error": "Project not found"}), 404
    
@app.route('/list_projects', methods=['GET'])
def list_projects():
    try:
        repository_list = github_handler.list_repositories()
        project_list = storage_handler.get_project_list_sql()
        projects_with_documentation = [p.get("id") for p in project_list if p.get('documentation_file_path')]
        return flask.jsonify({
            "repositories": repository_list,
            "projects": project_list,
            "documented_projects": projects_with_documentation
        }), 200
    except Exception as e:
        return flask.jsonify({"error": str(e)}), 500


@app.route('/document_project/<string:name>', methods=['POST'])
def document_project(name):
    project = curator.get_project_by_name(name)
    if project:
        data = flask.request.json
        model = data.get('model', None)
        response = curator.document_project(project=project, model=model)
        storage_handler.save_documentation_file(f"{project.formatted_name}_documentation.md", response)
        project.documentation_file_path = f"documentation/{project.formatted_name}_documentation.md"
        storage_handler.save_project_metadata_sql(project)
        return flask.jsonify(response), 200
    else:
        return flask.jsonify({"error": "Project not found"}), 404