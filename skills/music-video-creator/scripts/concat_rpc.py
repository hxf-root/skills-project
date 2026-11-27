import json
import os
import subprocess
from pathlib import Path

class MCP:
    def __init__(self, root):
        env = dict(os.environ, CONCAT_MCP_ROOTS=str(root))
        self.process = subprocess.Popen([os.environ.get("CONCAT_BIN", "concat"), '--mcp', 'headless'], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, text=True, env=env)
        self.sequence = 0
        self.request('initialize', {'protocolVersion': '2025-06-18', 'capabilities': {},
                                    'clientInfo': {'name': 'Codex short film edit', 'version': '1'}})
        self.send({'method': 'notifications/initialized'})

    def send(self, message):
        self.process.stdin.write(json.dumps({'jsonrpc': '2.0', **message}, ensure_ascii=False) + '\n')
        self.process.stdin.flush()

    def request(self, method, params=None):
        self.sequence += 1
        self.send({'id': self.sequence, 'method': method, 'params': params or {}})
        for line in self.process.stdout:
            response = json.loads(line)
            if response.get('id') == self.sequence:
                if 'error' in response:
                    raise RuntimeError(response['error'])
                return response['result']
        raise RuntimeError(f'Concat ended while processing {method}')

    def call(self, name, arguments=None):
        value = self.request('tools/call', {'name': name, 'arguments': arguments or {}})
        if value.get('isError'):
            raise RuntimeError(f'{name}: {value}')
        if 'structuredContent' in value:
            return value['structuredContent']
        try:
            return json.loads(value['content'][0]['text'])
        except (IndexError, KeyError, ValueError):
            return value

    def close(self):
        self.process.stdin.close()
        return self.process.wait(timeout=10)

