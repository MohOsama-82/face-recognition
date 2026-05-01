#############################import modules###################################################################################
import os
import cv2
import threading
import queue
from datetime import datetime,timedelta
import json
import subprocess
import time
import numpy as np
import socket
import random
import fcntl
import requests
from requests.auth import HTTPDigestAuth
import xml.etree.ElementTree as ET
import json
from updated_logger import get_logger1
import asyncio
logging1 = get_logger1()

################################Initialize queues##################################################
frame_queue1=queue.Queue()
q_speed=queue.Queue()
#########################Initialize variable#######################################################
static =None
flag=0
flag2=0
morning_flag=False
night_flag=False
d_flag=0
previous_id=0
####################################make log dierctory for not sent packets##################
dirImage="Image_Folder"
if not os.path.exists(dirImage):
    os.mkdir(dirImage,mode=0o777)
dirImage1=os.path.join((os.getcwd()+'/Image_Folder'),'Images')
if not os.path.exists(dirImage1):
    os.mkdir(dirImage1,mode=0o777)  
######################################################################## read configuration##################################
def read_app_config():
    f = open('app_config1.json')
    data_config = json.load(f)
    return data_config
parameters= read_app_config()
comparetime1=datetime.strptime(parameters["NIGHT-SWITCH"],"%H:%M:%S").time()
comparetime2=datetime.strptime(parameters["DAY-SWITCH"],"%H:%M:%S").time()
def check_valid(input,k):
    image = input[:,100:]
    image = cv2.resize(image, (640, 480))
    image1 = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    binary = cv2.adaptiveThreshold(image, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 61, 7)
    cont, _ = cv2.findContours(binary, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    
    if len(cont) == 0:
        return False  # No contours found, indicating an invalid frame
    
    c = max(cont, key=cv2.contourArea)
    value = cv2.contourArea(c)
    x, y, w, h = cv2.boundingRect(c)
    value1 = np.sum(image1 == 255)
    
    return value >= k and (x > 5 or value1 >= 220)


#################################################################################
def detect_vehicle2(frame2):
    global parameters
    global static,flag	
    d_area1=frame2[frame2.shape[0]-250:frame2.shape[0]-150,0:int(0.8*frame2.shape[1])]
    gray2 = cv2.cvtColor(d_area1, cv2.COLOR_BGR2GRAY)
    gray2 = cv2.GaussianBlur(gray2, (21, 21), 0)
    if static is None:
        if(not check_valid(frame2,17000)):
            current_date = datetime.now().strftime("%Y-%m-%d")
            previous_date=(datetime.now()-timedelta(days=1)).strftime("%Y-%m-%d")
            previous_filename =  f'{parameters["LANE"]}X{previous_date}-NRI.jpg'
        # Delete the previous image if it exists
            if os.path.isfile(previous_filename):
                os.remove(previous_filename)
            filename =  f'{parameters["LANE"]}X{current_date}-NRI.jpg'
            cv2.imwrite(filename, frame2)
            static=gray2
            return 0
        else:
            return 0
    else:
        diff_frame = cv2.absdiff(static, gray2)		
        thresh_frame = cv2.threshold(diff_frame,125, 255, cv2.THRESH_BINARY)[1]
        thresh_frame = cv2.dilate(thresh_frame, None, iterations = 2)		
        cnts,_ = cv2.findContours(thresh_frame.copy(),cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)				
        if len(cnts)>0 and flag==0:
            c=max(cnts,key=cv2.contourArea)
            _,_,w,_=cv2.boundingRect(c)
            area=cv2.contourArea(c)
            if(w>=15)and area>800:
                flag=1
                return flag
            else:
                flag=0
                return flag
        elif len(cnts)<=0 and flag==1:
            flag=0
            return flag	
        elif(len(cnts)<=0):
            flag=0
            return flag

#################################################################################################
def detect_vehicle(frame2):
    global parameters
    global static,flag2
    d_area=frame2[frame2.shape[0]-250:frame2.shape[0]-150,0:int(0.8*frame2.shape[1])]
    gray = cv2.cvtColor(d_area, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (21, 21), 0)
    if static is None:
        if(not check_valid(frame2,17000)):
            current_date = datetime.now().strftime("%Y-%m-%d")
            previous_date=(datetime.now()-timedelta(days=1)).strftime("%Y-%m-%d")
            previous_filename =  f'{parameters["LANE"]}X{previous_date}-DRI.jpg'
        # Delete the previous image if it exists
            if os.path.isfile(previous_filename):
                os.remove(previous_filename)
            filename =  f'{parameters["LANE"]}X{current_date}-DRI.jpg'
            cv2.imwrite(filename, frame2)
            static=gray
            return 0
        else:
            return 0
    else:
        diff_frame = cv2.absdiff(static, gray)		
        thresh_frame = cv2.threshold(diff_frame, 65, 255, cv2.THRESH_BINARY)[1]
        thresh_frame = cv2.dilate(thresh_frame, None, iterations = 2)		
        cnts,_ = cv2.findContours(thresh_frame.copy(),cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)		
        if len(cnts)>0 and flag2==0:
            c=max(cnts,key=cv2.contourArea)
            area=cv2.contourArea(c)
            _,_,w,_=cv2.boundingRect(c)
            if(w>=10 and area>500):
                flag2=1
                return flag2
            else:
                flag2=0
                return flag2
        elif len(cnts)<=0 and flag2==1:
            flag2=0
            return flag2	
        elif(len(cnts)<=0):
            flag2=0
            return flag2

####################################################
class VStream:
    def __init__(self, src, hostname, frame_queue, flagin=True):
        self.src = src
        self.hostname = hostname
        self.frame_queue = frame_queue
        self.flag = flagin
        self.capture = cv2.VideoCapture(src)
        self.running = True
        self.enqueue_frame=True
        self.loop=None

    async def update(self):
        while self.running:
            ret, frame = self.capture.read()
            if not ret:
                logging1.info(f'Error: Camera {self.hostname} is offline or encountered an issue.')
                self.running=False
                await self.reconnect_camera()
            else:
                if self.enqueue_frame:
                    self.frame_queue.put(frame)
            self.enqueue_frame = not self.enqueue_frame
            await asyncio.sleep(0)  # Yield control to other asyncio tasks
    async def reconnect_camera(self):
        while True:
            try:
                self.capture.release()
                self.capture = cv2.VideoCapture(self.src)
                if self.capture.isOpened():
                    logging1.info(f'Camera Connected {self.hostname}')
                    self.running=True
                    self.enqueue_frame=True
                    break
            except:
                
                logging1.info(f'Camera not pinging {self.hostname}')
                while(not self.check_ping(self.hostname)):
                    continue
                logging1.info(f'Camera pinged {self.hostname}')
                self.capture.release()
                self.capture = cv2.VideoCapture(self.src)
                if self.capture.isOpened():
                    logging1.info(f'Camera Connected {self.hostname}')
                    self.running=True
                    self.enqueue_frame=True
                    break
            await asyncio.sleep(1)

    async def check_ping(self, hostname):
        command = ['ping', '-c', '1', hostname]
        try:
            output = subprocess.check_output(command)
            response = output.decode('utf-8')
            if 'ttl' in response or 'TTL' in response:
                pingstatus = True
            else:
                pingstatus = False
        except Exception as e:
            pingstatus = False
        return pingstatus

    def start(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self.update())

    def stop(self):
        self.running = False
        if self.loop:
            self.loop.stop()
    def getframe(self):
        return self.frame
###################################################################



####################################################################################
# Create function to process frames and detect vehicles
def Display():
    global comparetime1,comparetime2,static,morning_flag,night_flag,check_flag
    while True:
        if not frame_queue1.empty():
            frame1 =frame_queue1.get()
            comaprevalue = datetime.strptime(datetime.now().time().strftime("%H:%M:%S"), "%H:%M:%S").time()
            if comparetime2 <= comaprevalue <= comparetime1:
                if morning_flag is False or type(morning_flag) is None:
                    static = None
                    morning_flag = True
                    night_flag = False
                d_flag = detect_vehicle(frame1)
                if  type(d_flag) != type(None) and d_flag != 0:
                    is_in_range = (time.localtime().tm_hour == 6 and time.localtime().tm_min >= 15) or (time.localtime().tm_hour == 6 and time.localtime().tm_min <=40)
                    is_in_range1 = (time.localtime().tm_hour == 16 and time.localtime().tm_min >= 30) or (time.localtime().tm_hour == 17 and time.localtime().tm_min <=15)
                    if(not is_in_range and not is_in_range1):
                        if (check_valid(frame1,7500)):
                            path = os.path.join(os.getcwd() + '/Image_Folder/Images',f'{parameters["LANE"]}X{speed}' + time_detection + '.jpg')
                            with open(path, 'wb') as image_file:
                                fcntl.flock(image_file, fcntl.LOCK_EX)
                                cv2.imwrite(path, frame1)
                                fcntl.flock(image_file, fcntl.LOCK_UN)
                            logging1.info(f"Day-Time images stored at {path} for eventid-{id_cred}")
                            logging1.info(f"current frame queue={frame_queue1.qsize()//2}")
                    else:
                        path = os.path.join(os.getcwd() + '/Image_Folder/Images',f'{parameters["LANE"]}X{speed}' + time_detection + '.jpg')
                        with open(path, 'wb') as image_file:
                            fcntl.flock(image_file, fcntl.LOCK_EX)
                            cv2.imwrite(path, frame1)
                            fcntl.flock(image_file, fcntl.LOCK_UN)
                        logging1.info(f"Day-Time 6 am Images stored at {path} for eventid-{id_cred}")
                    if(frame_queue1.size()>0): 
                        for _ in range(frame_queue1.size()//2):
                            frame_queue1.get()
                else:
                    continue
            else:
                if night_flag is False or type(night_flag) is None:
                    static = None
                    night_flag = True
                    morning_flag = False
                d_flag = detect_vehicle2(frame1)
                if type(d_flag) != type(None) and d_flag != 0:
                    speed, id_cred = get_speed()
                    time_detection=retrieve_time()
                    path = os.path.join(os.getcwd() + '/Image_Folder/Images',f'{parameters["LANE"]}X{speed}' + time_detection + '.jpg')
                    with open(path, 'wb') as image_file:
                        fcntl.flock(image_file, fcntl.LOCK_EX)
                        cv2.imwrite(path, frame1)
                        fcntl.flock(image_file, fcntl.LOCK_UN)
                    logging1.info(f"NIGHT-Time images stored at {path} for eventid-{id_cred}") 
                    if(frame_queue1.size()>0): 
                        for _ in range(frame_queue1.size()//2):
                            frame_queue1.get()
                    continue
                else:
                    continue
####################################################################       
################################################################start all threads
#Design for the main window of the ANPR 
def second_GUI(n,radar_host,radar_port,lane):
    cam1=VStream(n,parameters["CAMERA_IP"],frame_queue1) 
    ################## frame receiving thread
    threading.Thread(target=Display).start()#################################detection thread
    threading.Thread(target=decode_radar,args=(radar_host,radar_port,lane)).start()#####################speed detection thread
    cam1.start()
#############################################
# 
# ########
def start_execution():
    global parameters
    second_GUI(parameters["CAMERA_URL"],parameters["RADAR_IP"],int(parameters["RADAR_PORT"]),int(parameters["LANE"]))
##################start execution######################################################################################
if __name__=='__main__':    
    start_execution()