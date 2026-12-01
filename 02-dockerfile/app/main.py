from fastapi import FastAPI

app = FastAPI()
visit_count = 0

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/hello")
def hello():
    return {"message": "Hello World"}

@app.get("/visits")
def visits():
    global visit_count
    visit_count += 1
    return {"visits": visit_count}
