from .response import *
from .storage import DataStore


class CommandHandler:
    def __init__(self, storage):
        self.storage = storage
        self.command_count = 0

        self.commands = {
            "PING": self.ping,
            "ECHO": self.echo,
            "SET": self.set,
            "GET": self.get,
            "DEL": self.delete,
            "EXISTS": self.exists,
            "KEYS": self.keys,
            "FLUSHALL": self.flushall,
            "INFO":self.info
        }

    def execute(self, command, *args):
        self.command_count += 1
        cmd = self.commands.get(command.upper())
        if cmd:
            return cmd(*args)
        return error(f"Unknown command '{command}'")

    def ping(self, *args):
        return pong()

    def echo(self, *args):
        return simple_string(" ".join(args)) if args else simple_string("")

    def set(self, *args):
        if len(args) < 2:
            return error("wrong number of arguments for 'set' command")

        key = args[0]
        value = " ".join(args[1:])
        self.storage.set(key, value)
        return ok()

    def get(self, *args):
        if len(args) != 1:
            return error("wrong number of arguments for 'get' command")
        return bulk_string(self.storage.get(args[0]))

    def delete(self, *args):
        if not args:
            return error("wrong number of arguments for 'del' command")
        return integer(self.storage.delete(*args))

    def exists(self, *args):
        if not args:
            return error("wrong number of arguments for 'exists' command")
        return integer(self.storage.exists(*args))

    def keys(self, *args):
        pattern = args[0] if args else "*"
        keys = self.storage.keys(pattern)
        if not keys:
            return array([])
        return array([bulk_string(key) for key in keys])

    def flushall(self, *args):
        self.storage.flush()
        return ok()
    
    def info(self, *args):
        """Simplified INFO command for dictionary-based store."""
        memory_usage = self._get_memory_usage()
        key_count = len(self.storage.keys())

        info = {
            "server": {
                "redis_version": "7.0.0-custom",
                "redis_mode": "standalone",
                "uptime_in_seconds": int(time.time()),
            },
            "stats": {
                "total_commands_processed": self.command_count,
                "keyspace_hits": 0,
                "keyspace_misses": 0,
            },
            "memory": {
                "used_memory": memory_usage,
                "used_memory_human": self._format_bytes(memory_usage),
            },
            "keyspace": {
                "db0": f"keys={key_count},expires=0,avg_ttl=0",
            },
        }

        # Format info output like Redis-style
        sections = []
        for section, data in info.items():
            sections.append(f"# {section}")
            sections.extend(f"{k}:{v}" for k, v in data.items())
            sections.append("")  # blank line between sections

        return bulk_string("\r\n".join(sections))

