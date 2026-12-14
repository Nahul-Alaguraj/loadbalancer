import socket
import sys
def run_server():
    try:
        s = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
    except socket.error as err:
        print("failed to create socket")
        return


    s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1) #free socket for other programs once server is terminated
    s.bind(("127.0.0.1",65421)) #socket ready to bind at this port
    s.listen(5)
    print("server is listening")
    try:
        while True:
            c_conn,c_address = s.accept()
            print("Connected successfully")
            try:    
                while True:
                    data = c_conn.recv(1024)
                    if data:
                        print(f"Received from client {data}")
                        c_conn.sendall(data)
                    else:
                        print(f"client {c_address} disconnected")
                        break
            finally:
                c_conn.close()
            print(f"connection with {c_address} closed.")
    except KeyboardInterrupt:
        print("\n shutting down the server")
    finally:
        s.close()

if __name__=="__main__":
    run_server()

