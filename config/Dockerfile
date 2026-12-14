FROM python:latest
WORKDIR /app
RUN apt-get install -y curl
RUN npm install left-pad
RUN echo $(date +%s) > BUILD_TIME
RUN ls files/ > manifest.txt
