from redis_server import RedisServer


def main():
    server=RedisServer()

    try:
        server.start()
    except KeyboardInterrupt:
        print("\shutting down server")



if __name__=="__main__":
    main()
        

