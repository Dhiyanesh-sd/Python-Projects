from database.connection import run

def log_activity(user_id, action):
    run("INSERT INTO activity_logs(user_id,action) VALUES(?,?)", user_id, action)
