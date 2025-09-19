##conda install -c conda-forge google-cloud-aiplatform
#
#from google.cloud import aiplatform
#
## Initialize the Vertex AI client
#aiplatform.init(project='68164037093', location='us-west2')
#
## List all available models
#models = aiplatform.Model.list()
#
## Print the names of the models
#for model in models:
#    print(f"Model Name: {model.name}")

from litellm import completion
import os

os.environ['GEMINI_API_KEY'] = "AIzaSyBB9VowTVlr6B7mju5-I062PPkL-6avdjA"
response = completion(
    #model="gemini/gemini-pro", 
    model="gemini/gemini-2.0-flash",
    messages=[{"role": "user", "content": "write code for saying hi from LiteLLM"}]
)
print(response.choices[0].message.content)
