# Gunicorn settings used on Azure App Service (Free F1: 1 shared vCPU, 1 GB memory)
bind = "0.0.0.0:8000"
workers = 2
threads = 4
worker_class = "gthread"
timeout = 120
accesslog = "-"
errorlog = "-"
loglevel = "info"
