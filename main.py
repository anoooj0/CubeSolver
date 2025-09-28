from app import app

# WSGI entry point for deployment
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)

# Vercel requires this to be the WSGI app
application = app
