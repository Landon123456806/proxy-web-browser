from flask import Flask, request, Response
import requests
from urllib.parse import urljoin, urlparse

app = Flask(__name__)

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'])
def proxy(path):
    # Get the target URL from query parameter or form
    target_url = request.args.get('url') or request.form.get('url')
    
    if not target_url:
        return '''
        <html>
        <head>
            <title>Proxy Web Browser</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 50px; }
                input { padding: 10px; font-size: 16px; width: 400px; }
                button { padding: 10px 20px; font-size: 16px; cursor: pointer; }
            </style>
        </head>
        <body>
            <h1>Proxy Web Browser</h1>
            <form method="GET">
                <input type="text" name="url" placeholder="Enter URL (e.g., google.com)" autofocus>
                <button type="submit">Go</button>
            </form>
        </body>
        </html>
        '''
    
    # Ensure URL has protocol
    if not target_url.startswith(('http://', 'https://')):
        target_url = 'https://' + target_url
    
    # Add path if provided
    if path:
        target_url = urljoin(target_url, path)
    
    try:
        # Forward the request
        resp = requests.request(
            method=request.method,
            url=target_url,
            headers={key: value for key, value in request.headers if key.lower() not in ['host', 'connection']},
            data=request.get_data(),
            allow_redirects=False,
            timeout=10
        )
        
        # Return the response
        return Response(resp.content, status=resp.status_code, headers=dict(resp.headers))
    
    except Exception as e:
        return f"<h1>Error</h1><p>{str(e)}</p>", 400

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
