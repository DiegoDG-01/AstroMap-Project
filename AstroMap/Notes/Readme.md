# Changelog history

These notes are used to save logs for custom settings and configurations for different services and applications.

## 0.1.0 (2023-03-16)

### NGINX Configuration for Gzip Compression and Logging

In this document, we'll explain the steps required to enable gzip compression on an NGINX server and set up logging for
server activities on the system.

### Enable Gzip Compression

To enable gzip compression in NGINX, follow these steps:

1. **Edit NGINX Configuration**:
   Open the main NGINX configuration file in a text editor. It's typically located at `/etc/nginx/nginx.conf` or in a
   distribution-specific configuration directory.

2. **Enable Compression**:
   Within the `http` block, add or modify the following lines to enable gzip compression:

   ```nginx
   gzip on;
   
   gzip_comp_level 5; # Level of compression (1-9)
   gzip_buffers 16 8k; # Size of the buffer
   gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript;
    ```
