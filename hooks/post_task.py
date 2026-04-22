import os
import sys
import datetime

status = os.getenv("TASK_STATUS", "unknown")
task_id = os.getenv("TASK_ID", "unset")
timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()

print(f"[post] task_id={task_id} status={status} completed_at={timestamp}")

if status == "error":
    sys.exit(1)
