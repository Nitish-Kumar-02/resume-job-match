"""Skill taxonomy with aliases. Canonical name -> aliases (lowercase)."""
TAXONOMY = {
 # Languages
 "Python":["python","py"], "JavaScript":["javascript","js","es6","ecmascript"], "TypeScript":["typescript","ts"],
 "Java":["java"], "C":["c language"], "C++":["c++","cpp"], "C#":["c#","csharp"], "Go":["golang","go language"],
 "Rust":["rust"], "PHP":["php"], "Ruby":["ruby"], "Swift":["swift"], "Kotlin":["kotlin"], "Scala":["scala"],
 "R":["r programming"], "SQL":["sql"], "HTML":["html","html5"], "CSS":["css","css3"], "Bash":["bash","shell scripting","shell"],
 # Frontend
 "React":["react","react.js","reactjs"], "Next.js":["next.js","nextjs"], "Vue.js":["vue","vue.js","vuejs"],
 "Angular":["angular","angularjs"], "Redux":["redux"], "Tailwind CSS":["tailwind","tailwind css"],
 "Material UI":["material ui","mui"], "Sass":["sass","scss"], "Webpack":["webpack"], "Vite":["vite"],
 "React Native":["react native"], "Flutter":["flutter"], "jQuery":["jquery"], "Bootstrap":["bootstrap"],
 # Backend
 "Node.js":["node.js","nodejs","node"], "Express":["express","express.js"], "FastAPI":["fastapi"],
 "Django":["django"], "Flask":["flask"], "Spring Boot":["spring boot","spring"], "Laravel":["laravel"],
 "REST API":["rest api","restful","rest apis","rest"], "GraphQL":["graphql"], "gRPC":["grpc"],
 "WebSockets":["websocket","websockets","socket.io"], "Microservices":["microservices","micro-services"],
 "Celery":["celery"], "RabbitMQ":["rabbitmq"], "Kafka":["kafka","apache kafka"],
 # Databases
 "PostgreSQL":["postgresql","postgres"], "MySQL":["mysql"], "MongoDB":["mongodb","mongo"],
 "Redis":["redis"], "SQLite":["sqlite"], "Elasticsearch":["elasticsearch","elastic search"],
 "Firebase":["firebase","firestore"], "Supabase":["supabase"], "Prisma":["prisma"],
 "SQLAlchemy":["sqlalchemy"], "DynamoDB":["dynamodb"], "Cassandra":["cassandra"], "Neo4j":["neo4j"],
 # Cloud / DevOps
 "AWS":["aws","amazon web services"], "Azure":["azure","microsoft azure"], "GCP":["gcp","google cloud"],
 "Docker":["docker","docker compose"], "Kubernetes":["kubernetes","k8s"], "Terraform":["terraform"],
 "CI/CD":["ci/cd","continuous integration","continuous deployment","github actions","jenkins","gitlab ci"],
 "Linux":["linux","ubuntu"], "Git":["git","github","gitlab"], "Nginx":["nginx"], "Render":["render.com"],
 "Vercel":["vercel"], "Heroku":["heroku"], "Ansible":["ansible"], "Prometheus":["prometheus"],
 "Grafana":["grafana"], "Serverless":["serverless","aws lambda","lambda"],
 # ML / AI / Data
 "Machine Learning":["machine learning","ml models","ml"], "Deep Learning":["deep learning"],
 "scikit-learn":["scikit-learn","sklearn"], "TensorFlow":["tensorflow"], "PyTorch":["pytorch"],
 "Pandas":["pandas"], "NumPy":["numpy"], "NLP":["nlp","natural language processing"],
 "Computer Vision":["computer vision","opencv"], "LLM":["llm","large language model","gpt","openai"],
 "Data Analysis":["data analysis","data analytics"], "Data Visualization":["data visualization","tableau","power bi","matplotlib"],
 "Statistics":["statistics","statistical analysis"], "A/B Testing":["a/b testing","ab testing"],
 "Feature Engineering":["feature engineering"], "Model Deployment":["model deployment","mlops"],
 "Spark":["spark","apache spark","pyspark"], "Airflow":["airflow"], "ETL":["etl","data pipeline","data pipelines"],
 "Streamlit":["streamlit"], "XGBoost":["xgboost"], "Hugging Face":["hugging face","huggingface","transformers"],
 # Mobile / other dev
 "Android":["android"], "iOS":["ios"], "Testing":["unit testing","pytest","jest","testing","test automation","selenium","cypress"],
 "Agile":["agile","scrum","kanban"], "System Design":["system design","distributed systems"],
 "Data Structures":["data structures","algorithms","dsa"], "OOP":["oop","object oriented","object-oriented"],
 "Authentication":["authentication","jwt","oauth","auth"], "Payment Integration":["payment gateway","stripe","razorpay","payments"],
 "WordPress":["wordpress"], "Figma":["figma"], "UI/UX":["ui/ux","ux design","ui design"],
 "Excel":["excel","ms excel"], "PowerPoint":["powerpoint"], "Communication":["communication"],
 "Leadership":["leadership","team lead","mentoring"], "Problem Solving":["problem solving"],
 "Blockchain":["blockchain","web3","solidity"], "Cybersecurity":["cybersecurity","security","penetration testing"],
 "Networking":["networking","tcp/ip"], "Operating Systems":["operating systems"],
 "C# .NET":[".net","dotnet","asp.net"], "Three.js":["three.js","threejs"], "OpenLayers":["openlayers"],
 "Leaflet":["leaflet"], "D3.js":["d3.js","d3"], "Chart.js":["chart.js"],
 "Svelte":["svelte"], "Nuxt":["nuxt"], "Gatsby":["gatsby"], "Electron":["electron"],
 "TensorRT":["tensorrt"], "ONNX":["onnx"], "Vector Databases":["vector database","pinecone","faiss","chromadb"],
 "RAG":["rag","retrieval augmented"], "Prompt Engineering":["prompt engineering"],
 "dbt":["dbt"], "Snowflake":["snowflake"], "BigQuery":["bigquery"], "Hadoop":["hadoop"],
 "Jira":["jira"], "Confluence":["confluence"], "Notion":["notion"], "Slack":["slack"],
 "SEO":["seo"], "Digital Marketing":["digital marketing"], "Content Writing":["content writing"],
 "Financial Modeling":["financial modeling","financial modelling"], "Accounting":["accounting"],
 "Sales":["sales"], "Customer Support":["customer support"],
}
# categories for roadmap grouping (rough)
CATEGORY = {}
def _cat(names, cat):
    for n in names: CATEGORY[n]=cat
_cat(["Python","JavaScript","TypeScript","Java","C","C++","C#","Go","Rust","PHP","Ruby","Swift","Kotlin","Scala","R","SQL","HTML","CSS","Bash"],"Languages")
_cat(["React","Next.js","Vue.js","Angular","Redux","Tailwind CSS","Material UI","Sass","Webpack","Vite","React Native","Flutter","jQuery","Bootstrap","Svelte","Nuxt","Gatsby","Three.js","D3.js","Chart.js"],"Frontend")
_cat(["Node.js","Express","FastAPI","Django","Flask","Spring Boot","Laravel","REST API","GraphQL","gRPC","WebSockets","Microservices","Celery","RabbitMQ","Kafka","Authentication","Payment Integration","C# .NET"],"Backend")
_cat(["PostgreSQL","MySQL","MongoDB","Redis","SQLite","Elasticsearch","Firebase","Supabase","Prisma","SQLAlchemy","DynamoDB","Cassandra","Neo4j","Snowflake","BigQuery","Vector Databases"],"Databases")
_cat(["AWS","Azure","GCP","Docker","Kubernetes","Terraform","CI/CD","Linux","Git","Nginx","Render","Vercel","Heroku","Ansible","Prometheus","Grafana","Serverless"],"Cloud & DevOps")
_cat(["Machine Learning","Deep Learning","scikit-learn","TensorFlow","PyTorch","Pandas","NumPy","NLP","Computer Vision","LLM","Data Analysis","Data Visualization","Statistics","A/B Testing","Feature Engineering","Model Deployment","Spark","Airflow","ETL","Streamlit","XGBoost","Hugging Face","RAG","Prompt Engineering","dbt","Hadoop"],"ML & Data")

import re
_PATTERNS=[]
for canon, aliases in TAXONOMY.items():
    for a in sorted(set(aliases+[canon.lower()]), key=len, reverse=True):
        _PATTERNS.append((canon, re.compile(r'(?<![a-z0-9+#.])'+re.escape(a)+r'(?![a-z0-9+#])', re.I)))

def extract_skills(text):
    found={}
    low=text.lower()
    for canon, pat in _PATTERNS:
        n=len(pat.findall(low))
        if n: found[canon]=found.get(canon,0)+n
    return found  # canonical -> mention count
