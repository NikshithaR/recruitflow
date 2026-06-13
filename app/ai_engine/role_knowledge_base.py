
# Role Knowledge Base, Domain Taxonomy, and Skill Synonyms

# Skill synonyms for better matching (case-insensitive)
SKILL_SYNONYMS = {
    "python": ["python", "python3", "python 3.x", "py"],
    "java": ["java", "java 8", "java 11", "java 17", "jdk"],
    "javascript": ["javascript", "js", "ecmascript"],
    "typescript": ["typescript", "ts"],
    "react": ["react", "react.js", "reactjs"],
    "vue": ["vue", "vue.js", "vuejs"],
    "angular": ["angular", "angular.js", "angularjs"],
    "nodejs": ["node", "node.js", "nodejs", "expressjs", "express.js"],
    "fastapi": ["fastapi", "fast api"],
    "django": ["django", "django rest framework", "drf"],
    "springboot": ["spring boot", "springboot"],
    "docker": ["docker", "containerization"],
    "kubernetes": ["kubernetes", "k8s"],
    "aws": ["aws", "amazon web services"],
    "gcp": ["gcp", "google cloud platform"],
    "azure": ["azure", "microsoft azure"],
    "machinelearning": ["machine learning", "ml", "machinelearning"],
    "deeplearning": ["deep learning", "dl", "deeplearning"],
    "tensorflow": ["tensorflow", "tf"],
    "pytorch": ["pytorch", "torch"],
    "sql": ["sql", "structured query language"],
    "postgresql": ["postgresql", "postgres", "postgre sql"],
    "mysql": ["mysql", "my sql"],
    "mongodb": ["mongodb", "mongo db"],
    "git": ["git", "github", "gitlab", "bitbucket"],
    "ci/cd": ["ci/cd", "cicd", "continuous integration", "continuous deployment"],
    "html": ["html", "html5"],
    "css": ["css", "css3", "sass", "scss", "less"],
    "tailwindcss": ["tailwind css", "tailwindcss"],
    "restapi": ["rest api", "restful api", "restapis"],
}

DOMAIN_TAXONOMY = {
    "Backend Engineering": ["Python", "Java", "Go", "Node.js", "FastAPI", "Django", "Spring Boot", "REST APIs", "GraphQL", "SQL", "PostgreSQL", "MySQL", "Redis", "MongoDB"],
    "Frontend Engineering": ["React", "Vue", "Angular", "JavaScript", "TypeScript", "HTML", "CSS", "Tailwind CSS", "Next.js", "SASS", "Webpack"],
    "Full Stack Development": ["React", "Python", "FastAPI", "Django", "Node.js", "MongoDB", "PostgreSQL", "REST APIs", "TypeScript", "Docker"],
    "Data & Analytics": ["SQL", "Python", "Excel", "Pandas", "NumPy", "Tableau", "Power BI", "PostgreSQL", "BigQuery", "Snowflake"],
    "ML & AI": ["Python", "TensorFlow", "PyTorch", "Scikit-learn", "Pandas", "NumPy", "Jupyter", "LLMs", "LangChain", "Machine Learning", "Deep Learning"],
    "DevOps & Cloud": ["Docker", "Kubernetes", "AWS", "Azure", "GCP", "CI/CD", "Jenkins", "Terraform", "Ansible", "Linux"],
    "Mobile Development": ["Swift", "Kotlin", "Java", "React Native", "Flutter", "iOS", "Android", "Xcode", "Android Studio"],
    "Cybersecurity": ["Penetration Testing", "Network Security", "Firewalls", "SIEM", "IDS", "Nmap", "Wireshark", "Ethical Hacking", "CISSP"],
    "Embedded Systems": ["C", "C++", "Assembly", "Arduino", "Raspberry Pi", "RTOS", "Microcontrollers", "Embedded Linux"]
}

ROLE_KNOWLEDGE_BASE = {
    "Python Developer": {
        "required_skills": ["Python"],
        "preferred_skills": ["FastAPI", "Django", "REST APIs", "SQL", "Docker", "PostgreSQL"],
        "domain_tags": ["Backend Engineering"],
        "seniority_range": ["Fresher", "Junior", "Mid-level", "Senior"],
        "related_roles": ["Backend Engineer", "Data Engineer", "Full Stack Developer"]
    },
    "Backend Engineer": {
        "required_skills": ["Python", "Java", "Go", "Node.js"],
        "preferred_skills": ["FastAPI", "Spring Boot", "REST APIs", "GraphQL", "PostgreSQL", "Docker"],
        "domain_tags": ["Backend Engineering"],
        "seniority_range": ["Junior", "Mid-level", "Senior"],
        "related_roles": ["Python Developer", "Full Stack Developer", "DevOps Engineer"]
    },
    "Java Developer": {
        "required_skills": ["Java"],
        "preferred_skills": ["Spring Boot", "REST APIs", "SQL", "Docker", "Kubernetes"],
        "domain_tags": ["Backend Engineering"],
        "seniority_range": ["Fresher", "Junior", "Mid-level", "Senior"],
        "related_roles": ["Backend Engineer", "Full Stack Developer"]
    },
    "Go Developer": {
        "required_skills": ["Go"],
        "preferred_skills": ["Gin", "Fiber", "REST APIs", "Docker", "PostgreSQL", "Redis"],
        "domain_tags": ["Backend Engineering"],
        "seniority_range": ["Junior", "Mid-level", "Senior"],
        "related_roles": ["Backend Engineer", "DevOps Engineer"]
    },
    "Node.js Developer": {
        "required_skills": ["JavaScript", "Node.js"],
        "preferred_skills": ["Express.js", "TypeScript", "REST APIs", "MongoDB", "PostgreSQL"],
        "domain_tags": ["Backend Engineering"],
        "seniority_range": ["Fresher", "Junior", "Mid-level", "Senior"],
        "related_roles": ["Backend Engineer", "Full Stack Developer"]
    },
    "Frontend Developer": {
        "required_skills": ["HTML", "CSS", "JavaScript"],
        "preferred_skills": ["React", "TypeScript", "Tailwind CSS", "Next.js", "REST APIs"],
        "domain_tags": ["Frontend Engineering"],
        "seniority_range": ["Fresher", "Junior", "Mid-level", "Senior"],
        "related_roles": ["Full Stack Developer", "UI/UX Engineer"]
    },
    "React Developer": {
        "required_skills": ["React", "JavaScript"],
        "preferred_skills": ["TypeScript", "Redux", "Tailwind CSS", "Next.js", "React Query"],
        "domain_tags": ["Frontend Engineering"],
        "seniority_range": ["Fresher", "Junior", "Mid-level", "Senior"],
        "related_roles": ["Frontend Developer", "Full Stack Developer"]
    },
    "Vue.js Developer": {
        "required_skills": ["Vue.js", "JavaScript"],
        "preferred_skills": ["TypeScript", "Vuetify", "Nuxt.js", "REST APIs"],
        "domain_tags": ["Frontend Engineering"],
        "seniority_range": ["Fresher", "Junior", "Mid-level", "Senior"],
        "related_roles": ["Frontend Developer", "Full Stack Developer"]
    },
    "Angular Developer": {
        "required_skills": ["Angular", "TypeScript"],
        "preferred_skills": ["RxJS", "NgRx", "REST APIs", "Material Design"],
        "domain_tags": ["Frontend Engineering"],
        "seniority_range": ["Junior", "Mid-level", "Senior"],
        "related_roles": ["Frontend Developer", "Full Stack Developer"]
    },
    "Full Stack Developer": {
        "required_skills": ["JavaScript", "Python", "React", "REST APIs"],
        "preferred_skills": ["TypeScript", "FastAPI", "Django", "MongoDB", "Docker"],
        "domain_tags": ["Full Stack Development"],
        "seniority_range": ["Junior", "Mid-level", "Senior"],
        "related_roles": ["Frontend Developer", "Backend Engineer", "Python Developer"]
    },
    "Data Analyst": {
        "required_skills": ["Python", "SQL", "Excel"],
        "preferred_skills": ["Pandas", "NumPy", "Tableau", "Power BI", "PostgreSQL"],
        "domain_tags": ["Data & Analytics"],
        "seniority_range": ["Fresher", "Junior", "Mid-level", "Senior"],
        "related_roles": ["Data Scientist", "Business Analyst"]
    },
    "Data Scientist": {
        "required_skills": ["Python", "Machine Learning", "SQL"],
        "preferred_skills": ["Pandas", "NumPy", "Scikit-learn", "TensorFlow", "PyTorch"],
        "domain_tags": ["ML & AI", "Data & Analytics"],
        "seniority_range": ["Junior", "Mid-level", "Senior"],
        "related_roles": ["Machine Learning Engineer", "Data Analyst"]
    },
    "Machine Learning Engineer": {
        "required_skills": ["Python", "Machine Learning", "TensorFlow", "PyTorch"],
        "preferred_skills": ["Scikit-learn", "Pandas", "NumPy", "LLMs", "LangChain", "Docker"],
        "domain_tags": ["ML & AI"],
        "seniority_range": ["Junior", "Mid-level", "Senior"],
        "related_roles": ["Data Scientist", "AI Engineer"]
    },
    "AI Engineer": {
        "required_skills": ["Python", "Machine Learning", "LLMs"],
        "preferred_skills": ["LangChain", "TensorFlow", "PyTorch", "RAG", "Prompt Engineering"],
        "domain_tags": ["ML & AI"],
        "seniority_range": ["Junior", "Mid-level", "Senior"],
        "related_roles": ["Machine Learning Engineer", "Data Scientist"]
    },
    "DevOps Engineer": {
        "required_skills": ["Docker", "Linux"],
        "preferred_skills": ["Kubernetes", "AWS", "Azure", "CI/CD", "Terraform", "Jenkins"],
        "domain_tags": ["DevOps & Cloud"],
        "seniority_range": ["Junior", "Mid-level", "Senior"],
        "related_roles": ["Cloud Engineer", "Backend Engineer"]
    },
    "Cloud Engineer": {
        "required_skills": ["AWS", "Azure", "GCP"],
        "preferred_skills": ["Docker", "Kubernetes", "Terraform", "CI/CD", "Linux"],
        "domain_tags": ["DevOps & Cloud"],
        "seniority_range": ["Junior", "Mid-level", "Senior"],
        "related_roles": ["DevOps Engineer", "Site Reliability Engineer"]
    },
    "Site Reliability Engineer": {
        "required_skills": ["Linux", "Python"],
        "preferred_skills": ["Kubernetes", "Docker", "AWS", "Prometheus", "Grafana"],
        "domain_tags": ["DevOps & Cloud"],
        "seniority_range": ["Mid-level", "Senior"],
        "related_roles": ["DevOps Engineer", "Cloud Engineer"]
    },
    "iOS Developer": {
        "required_skills": ["Swift", "iOS"],
        "preferred_skills": ["SwiftUI", "UIKit", "Xcode", "Core Data", "REST APIs"],
        "domain_tags": ["Mobile Development"],
        "seniority_range": ["Fresher", "Junior", "Mid-level", "Senior"],
        "related_roles": ["Mobile Developer", "Android Developer"]
    },
    "Android Developer": {
        "required_skills": ["Kotlin", "Java", "Android"],
        "preferred_skills": ["Jetpack Compose", "Android Studio", "Room", "REST APIs"],
        "domain_tags": ["Mobile Development"],
        "seniority_range": ["Fresher", "Junior", "Mid-level", "Senior"],
        "related_roles": ["Mobile Developer", "iOS Developer"]
    },
    "React Native Developer": {
        "required_skills": ["React", "JavaScript"],
        "preferred_skills": ["React Native", "TypeScript", "Expo", "REST APIs"],
        "domain_tags": ["Mobile Development"],
        "seniority_range": ["Fresher", "Junior", "Mid-level", "Senior"],
        "related_roles": ["Mobile Developer", "Frontend Developer"]
    },
    "Flutter Developer": {
        "required_skills": ["Dart", "Flutter"],
        "preferred_skills": ["Firebase", "REST APIs", "Mobile Development"],
        "domain_tags": ["Mobile Development"],
        "seniority_range": ["Fresher", "Junior", "Mid-level", "Senior"],
        "related_roles": ["Mobile Developer", "Frontend Developer"]
    },
    "Cybersecurity Analyst": {
        "required_skills": ["Network Security", "Penetration Testing"],
        "preferred_skills": ["SIEM", "Firewalls", "Nmap", "Wireshark", "Ethical Hacking"],
        "domain_tags": ["Cybersecurity"],
        "seniority_range": ["Junior", "Mid-level", "Senior"],
        "related_roles": ["Security Engineer", "Penetration Tester"]
    },
    "Security Engineer": {
        "required_skills": ["Cybersecurity", "Network Security"],
        "preferred_skills": ["Penetration Testing", "SIEM", "IDS", "CISSP", "Python"],
        "domain_tags": ["Cybersecurity"],
        "seniority_range": ["Mid-level", "Senior"],
        "related_roles": ["Cybersecurity Analyst", "Penetration Tester"]
    },
    "Embedded Systems Engineer": {
        "required_skills": ["C", "C++"],
        "preferred_skills": ["Assembly", "Microcontrollers", "RTOS", "Arduino", "Raspberry Pi"],
        "domain_tags": ["Embedded Systems"],
        "seniority_range": ["Junior", "Mid-level", "Senior"],
        "related_roles": ["Firmware Engineer", "IoT Developer"]
    },
    "Firmware Engineer": {
        "required_skills": ["C", "C++", "Assembly"],
        "preferred_skills": ["RTOS", "Microcontrollers", "Embedded Linux", "IoT"],
        "domain_tags": ["Embedded Systems"],
        "seniority_range": ["Mid-level", "Senior"],
        "related_roles": ["Embedded Systems Engineer", "IoT Developer"]
    }
}
