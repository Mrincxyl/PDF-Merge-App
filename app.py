from flask import Flask, request, render_template, send_file, after_this_request
import PyPDF2
import os
import shutil
import uuid

app = Flask(__name__)
UPLOAD_BASE = "uploads"
os.makedirs(UPLOAD_BASE, exist_ok=True)

@app.route("/", methods=["GET", "POST"])
def upload_and_merge():
    if request.method == "POST":
        for folder in os.listdir(UPLOAD_BASE):
            folder_path = os.path.join(UPLOAD_BASE,folder)
            if os.path.isdir(folder_path):
                shutil.rmtree(folder_path)

        session_folder = os.path.join(UPLOAD_BASE,str(uuid.uuid4()))
        os.makedirs(session_folder,exist_ok=True) 

        files = request.files.getlist("files")

        file_paths = []
        for file in files:
            path = os.path.join(session_folder,file.filename)
            file.save(path)
            file_paths.append(path)

        merger = PyPDF2.PdfMerger()
        for pdf in file_paths:
            merger.append(pdf)

        merged_file = os.path.join(session_folder,"merged_output.pdf")
        merger.write(merged_file)
        merger.close()

        @after_this_request
        def cleanup(response):
            shutil.rmtree(session_folder,ignore_errors=True)
            return response
                
        return send_file(merged_file,as_attachment=True)
    
    return render_template("index.html")   

if __name__ == "__main__":
    app.run(host="0.0.0.0")
