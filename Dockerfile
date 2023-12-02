# docker build -t dance_machine .

# Use an official Python runtime as a parent image
# TODO python:3.10-slim might make this smaller
FROM python:3.10

# Set the working directory in the container
WORKDIR /usr/src/app

# Copy the current directory contents into the container at /usr/src/app
COPY . .

# Install gcc and other necessary build tools
# TODO: ought to uninstall these for a smaller image
# Note blender and everything after it need to stick around
RUN apt-get update && apt-get install -y \
    build-essential \
    blender \
	libsm6 libegl1 \
    && rm -rf /var/lib/apt/lists/*

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Make port 80 available to the world outside this container
EXPOSE 80

# Define environment variable
ENV NAME World

# Run app.py when the container launches
CMD ["python", "dance_robot.py"]
