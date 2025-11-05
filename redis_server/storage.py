import fnmatch


class DataStore:
    def __init__(self):
        self._data = {}

    def ping(self):
        """PING -> PONG"""
        return "PONG"

    def echo(self, message):
        """ECHO message -> message"""
        return message

    def set(self, key, value):
        """SET key value"""
        self._data[key] = value
        return "OK"

    def get(self, key):
        """GET key"""
        return self._data.get(key, None)

    def delete(self, *keys):
        """DEL key [key ...]"""
        count = 0
        for key in keys:
            if key in self._data:
                del self._data[key]
                count += 1
        return count

    def exists(self, *keys):
        """EXISTS key [key ...]"""
        return sum(1 for key in keys if key in self._data)

    def keys(self, pattern="*"):
        """KEYS pattern"""
        return [key for key in self._data if fnmatch.fnmatch(key, pattern)]

    def flushall(self):
        """FLUSHALL -> clears all data"""
        self._data.clear()
        return "OK"
