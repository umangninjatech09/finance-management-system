import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'finance.settings')

app = Celery('finance')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()



'''

Notifications: Implement simple alerts for low balance or exceeded budget using smtplib to send email alerts.	
Dockerize the project	
Proper input validation (Half)	
'''