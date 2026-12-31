# Smart HR Compensation Analytics

Streamlit -> FastAPI -> MySQL

1. pip install -r requirements.txt
2. Set your MySQL password in .env (see .env.example)
3. First-time setup only: python import_data.py (replaces existing tables)
4. uvicorn main:app --reload
5. In a second terminal: streamlit run app.py
