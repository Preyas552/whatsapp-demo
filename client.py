#!/usr/bin/env python3
"""
WhatsApp-like Chat Client Entry Point
"""

from client_gui import ChatGUI

import argparse

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='WhatsApp-like Chat Client')
    parser.add_argument('--host', default='127.0.0.1', help='Server host IP')
    parser.add_argument('--port', type=int, default=5555, help='Server port')
    args = parser.parse_args()

    app = ChatGUI(host=args.host, port=args.port)
    app.start()
