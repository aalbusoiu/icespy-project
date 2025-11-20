# Specify the base image
FROM python:3.10-slim 
#--platform=linux/x86_64

# Set the working directory in the container
WORKDIR /app

# Copy requirements.txt and install dependencies
COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip

RUN pip install --upgrade pip setuptools wheel

# RUN pip install --no-cache-dir tensorflow==2.8.0 -f https://tf.kmtea.eu/whl/stable.html

RUN pip install --no-cache-dir -r requirements.txt

RUN pip install --no-cache-dir tensorflow-cpu

# Copy the entire project directory into the container
COPY . .

# Expose the port the app runs on
EXPOSE 8000

ENV TF_CPP_MIN_LOG_LEVEL=2

# Start the server
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8000", "--certfile=cert.pem", "--keyfile=key.pem", "api_server:app"]

# CMD ["python", "main.py"]

# To manually install tensorflow:
# docker run -it python:3.10-slim /bin/bash
# pip install tensorflow

# To build the image:
# docker build -t ice_spy .

# To run the container:
# docker run -p 8000:8000 ice_spy