ALERTS = ("SELECT message,at FROM notifications WHERE user_id=? ORDER BY id DESC", [])

LOGS = ("""SELECT u.username,a.action,a.at FROM activity_logs a
    LEFT JOIN users u ON u.id=a.user_id ORDER BY a.id DESC""", [])
