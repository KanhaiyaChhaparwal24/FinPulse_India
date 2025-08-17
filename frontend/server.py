#!/usr/bin/env python3
"""
FinPulse India - Development Server
A simple HTTP server for the modern frontend
"""

import http.server
import socketserver
import webbrowser
import os
import sys
from pathlib import Path

# Configuration
PORT = 3000
HOST = 'localhost'

class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """Custom HTTP request handler with CORS and caching headers"""
    
    def end_headers(self):
        # Add CORS headers
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        
        # Disable caching for development
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        
        super().end_headers()

    def do_OPTIONS(self):
        """Handle OPTIONS requests for CORS"""
        self.send_response(200)
        self.end_headers()

    def log_message(self, format, *args):
        """Custom log message format"""
        print(f"🌐 {self.address_string()} - {format % args}")

def main():
    """Main function to start the development server"""
    
    # Change to the script's directory
    script_dir = Path(__file__).parent.absolute()
    os.chdir(script_dir)
    
    # Check if index.html exists
    if not os.path.exists('index.html'):
        print("❌ Error: index.html not found in current directory")
        print(f"📁 Current directory: {script_dir}")
        sys.exit(1)
    
    # Create server
    try:
        with socketserver.TCPServer((HOST, PORT), CustomHTTPRequestHandler) as server:
            server.allow_reuse_address = True
            
            print("🚀 FinPulse India Development Server")
            print("=" * 50)
            print(f"📍 Server: http://{HOST}:{PORT}")
            print(f"📂 Directory: {script_dir}")
            print(f"🌐 Open: http://{HOST}:{PORT}")
            print("⏹️  Press Ctrl+C to stop")
            print("=" * 50)
            
            # Open browser automatically
            try:
                webbrowser.open(f'http://{HOST}:{PORT}')
                print("🌍 Opening browser...")
            except Exception as e:
                print(f"⚠️  Could not open browser: {e}")
            
            # Start server
            print("✅ Server started successfully!")
            server.serve_forever()
            
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"❌ Port {PORT} is already in use!")
            print(f"💡 Try a different port: python server.py {PORT + 1}")
        else:
            print(f"❌ Server error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
        print("🔄 To restart: python server.py")

if __name__ == '__main__':
    # Allow custom port from command line
    if len(sys.argv) > 1:
        try:
            PORT = int(sys.argv[1])
        except ValueError:
            print(f"❌ Invalid port number: {sys.argv[1]}")
            print("💡 Usage: python server.py [port]")
            sys.exit(1)
    
    main()
