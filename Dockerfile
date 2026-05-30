# Use official Nginx image to serve static site
FROM nginx:alpine
# Remove default nginx content
RUN rm -rf /usr/share/nginx/html/*
# Copy site files into nginx html directory
COPY . /usr/share/nginx/html
# Expose HTTP port
EXPOSE 80
# Start nginx in foreground
CMD ["nginx", "-g", "daemon off;"]
