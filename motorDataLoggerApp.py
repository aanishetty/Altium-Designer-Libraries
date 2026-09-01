import customtkinter as ctk
import serial.tools.list_ports
import serial
import json
import threading
import csv
import time
from tkinter import filedialog

app = ctk.CTk()
app.title("Motor Data Logger App")
app.geometry("450x675")
app.resizable(False, False)

#Create StringVars to hold the dynamic part of the label text
firmwareVersionVar = ctk.StringVar(value="")
serialNumberVar = ctk.StringVar(value="")
motorDiagVar = ctk.StringVar(value="")
motorStatusVar = ctk.StringVar(value="")
motorImpedanceVar = ctk.StringVar(value="")
motorErrorVar = ctk.StringVar(value="")
motorPOSTStepVar = ctk.StringVar(value="")
motorPOSTResultVar = ctk.StringVar(value="")
countVar = ctk.StringVar(value="")
timeoutVar = ctk.StringVar(value="")
failVar = ctk.StringVar(value="")

#Create StringVars to hold the dynamic part of the label text
motorDiagRadioVar = ctk.IntVar(value="0")
motorPOSTRadioVar = ctk.IntVar(value="0")

def scanButton_event():
    ports = list(serial.tools.list_ports.comports())
    port_list = [f"{port.device} - {port.description} " for port in ports]
    selectPortComboBox.configure(values=port_list) #update ComboBox with scanned ports

def selectPort_event(event):
    selected_port = selectPortComboBox.get()
    if selected_port != "Select COM Port ...":
        connectButton.configure(state="normal") # Enable Connect Button
    print(f"Port Selected:  {selected_port}")

def connectButton_event():
    global ser
    selected_port = selectPortComboBox.get().split(" ")[0]  # Get the COM Port part only
    print (selected_port)
    if selected_port:
        try:
            #Try to open a serial connection
            ser = serial.Serial(port=selected_port, baudrate=115200, bytesize=serial.EIGHTBITS, parity=serial.PARITY_NONE, stopbits=serial.STOPBITS_ONE, timeout=1)
            print(f"Connected to {selected_port}")

            #Get Version
            ser.write(b'v\r\n') # Send data with CR+LF
            echo = ser.read_until(b'v' + b'\r\n') # Read Echo and Discard
            response = ser.read_until(b'\r\n') # Now read the real response from the device
            data = json.loads(response) # Get the second line
            firmware_version = data['version']
            firmwareVersionVar.set(firmware_version) # Update the StringVar
            update_firmware_label() # Call function to update label text
            print("Firmware Version: " + firmware_version)

            #Get Serial Number
            #This kinda sucks but the CliBuffer_ReceiveChar() in function echoes back each character upon receipt
            #With long strings this might result in FW missing transmitted characters. Transmitting characters one by one with delay is necessary
            for char in 'config serial\r\n':
                ser.write(char.encode('ascii'))
                time.sleep(0.01) # Adjust Delay if needed

            echo = ser.read_until(b'config serial' + b'\r\n') # Read and discard echo
            print(echo)
            response = ser.read_until(b'\r\n')
            print(response)
            data = json.loads(response) # get the second line
            serial_number = data ['system']
            serialNumberVar.set(serial_number) # update the stringvar
            update_serialnumber_label() # call function to update text label
            print("Serial Number: " + serial_number)

            motorDiagButton.configure(state="normal")
            motorPOSTButton.configure(state="normal")
            motorDiagRadioButton.configure(state="normal")
            motorPOSTRadioButton.configure(state="normal")

        except Exception as e:
            print("Failed to Connect: {e}")

def update_firmware_label():
    firmwareVersionLabel.configure(text="FIRMWARE VERSION: " + firmwareVersionVar.get())

def update_serialnumber_label():
    serialNumberLabel.configure(text="SERIAL NUMBER " + serialNumberVar.get())

#Serial Port Settings Frame

serialPortframe = ctk.CTkFrame(master=app, width=320, height=200, corner_radius=10)
serialPortframe.grid(row=0, column=0, padx=20, pady=20)

scanButton = ctk.CTkButton(master=serialPortframe, text="Scan", text_color="black", width=75, fg_color= '#2AA1E9', command=scanButton_event)
scanButton.grid(row=0, column=0, padx=(10,5), pady=(10,0))

selectPortComboBox = ctk.CTkComboBox(master=serialPortframe, fg_color= '#2AA1E9', width=300, justify='center', command= selectPort_event)
selectPortComboBox.set("Select COM Port ...")
selectPortComboBox.grid(row=0, column=1, padx=(5,10), pady=(10,2))

connectButton = ctk.CTkButton(master=serialPortframe, text="Connect", text_color="black", width=300, fg_color='#2AA1E9', state="disabled", command=connectButton_event())
connectButton.grid(row=0, column=1, padx=(5,10), pady=(2,5))

firmwareVersionLabel = ctk.CTkLabel(master=serialPortframe, text="FIRMWARE VERSION: ", fg_color='transparent')
firmwareVersionLabel.grid(row=2, column=1, padx=(5,10), pady=(2,0), sticky="w")

serialNumberLabel = ctk.CTkLabel(master=serialPortframe, text="SERIAL NUMBER: ", fg_color='transparent')
serialNumberLabel.grid(row=3, column=1, padx=(5,10), pady=(0,2), sticky="w")

def clearMotorFrameLabels():
    motorDiagResult = str('')
    motorStatusResult = str('')
    motorImepdanceResult = str('')
    motorErrorResult = str('')

    motorDiagVar.set(motorDiagResult)
    motorStatusVar.set(motorStatusResult)
    motorImpedanceVar.set(motorImepdanceResult)
    motorErrorVar.set(motorErrorResult)

    update_motorDiag_label()
    update_motorStatus_label()
    update_motorUpdate_label()
    update_motorError_label()

    motorPOSTstep = str('')
    motorPOSTresult = str('')

    motorPOSTStepVar.set(motorPOSTstep)
    motorPOSTResultVar.set(motorPOSTresult)

    update_motorPOSTStep_label()
    update_motorPOSTResult_label()

def motorDiagButton_event():
    print("Motor Diagnose Button Pressed")
    cleanMotorFrameLabels()
    for char in 'motor diag\r\n':
        ser.write(char.encode('ascii'))
        time.sleep(0.01)
    time.sleep(2)
    echo = ser.read_until(b'motor diag' +b'\r\n')
    response = ser.read_until(b'\r\n')
    print(response)
    data = json.load(response)
    if 'diag' in data and 'impedance' in data:
        motorDiagResult = str(data['diag'])
        motorStatusResult = str(data['status'])
        motorImpedanceResult = str(data['impedance'])
        motorErrorResult = 'None'
    elif 'error' in data:
        motorDiagResult = 'N/A'
        motorStatusResult = 'N/A'
        motorImpedanceResult = 'N/A'
        motorErrorResult = str(data['error'])
    motorDiagVar.set(motorDiagResult)
    motorStatusVar.set(motorStatusResult)
    motorImpedanceVar.set(motorImpedanceResult)
    motorErrorVar.set(motorErrorResult)
    update_motorDiag_label()
    update_motorStatus_label()
    update_motorImpedance_label()
    update_motorError_label()
    return motorDiagResult, motorStatusResult, motorImpedanceResult, motorErrorResult

def update_motorDiag_label():
    motorDiagLabel.configure(text="MOTOR DIAG RESULT : " + motorDiagVar.get())

def update_motorStatus_label():
    motorStatusLabel.configure(text="MOTOR DIAG STATUS : " + motorStatusVar.get())

def update_motorImpedance_label():
    motorImpedanceLabel.configure(text="MOTOR IMPEDANCE (Ohms) : " + motorStatusVar.get())

def update_motorError_label():
    motorErrorLabel.configure(text="MOTOR ERROR STATUS : " + motorStatusVar.get())

def motorPostButton_event():
    print("Motor Post Button Pressed")
    motorDiagButton.configure(state="diabled")
    for char in 'motor post\r\n':
        ser.write(char.encode('ascii'))
        time.sleep(0.01)
    time.sleep(2)
    echo = ser.read_until(b'motor post' +b'\r\n')

    motorPOSTstep = "N/A"
    motorPOSTResult = "N/A"

    start_time =  time.time()
    timeout = 35

    while(time.time()-start_time) < timeout:
        line = ser.readline().decode('ascii').strip()
        if not line:
            continue

        try:
            data = json.loads(line)
        except json.JSONDecodeError:
            print("Could not parse line", line)
            continue

        if "step" in data:
            motorPOSTstep = data['step']
            print("Motor Post Step: " + motorPOSTstep)
        if "post" in data:
            motorPOSTResult = data['post']
            print("Motor Post Result: " + motorPOSTResult)
            break

        print("Step:", motorPOSTstep)
        print("Post Result:", motorPOSTResult)

        motorPOSTStepVar.set(motorPOSTstep)
        motorPOSTResultVar.set(str(motorPOSTResult))
        update_motorPOSTStep_label()
        update_motorPOSTResult_label()

        motorDiagButton.configure(state="normal")

        return motorPOSTstep, motorPOSTResult

def update_motorPOSRStep_label():
    motorPOSTStepLabel.configure(text="MOTOR POST STEP : " + motorPOSTStepVar.get())

def update_motorPOSTResult_label():
    motorPOSTResultLabel.configure(text="MOTOR POST RESULT : " + motorPOSTResultVar.get())

#Motor Settings Frame
motorFrame = ctk.CTkFrame(master=app, width=400, height=285, corner_radius=10)
motorFrame.grid_propagate(False)
motorFrame.grid(row=2, column=0, padx=20, pady=20)

motorDiagButton = ctk.CTkButton(master=motorFrame, text="MOTOR DIAGNOSE", text_color="black", state="disabled", width=75, fg_color='#2AA1E9', command=motorDiagButton_event)
motorDiagButton.grid(row=0, column=0, padx=10, pady=(10,0), sticky="w")

motorDiagLabel = ctk.CTkLabel(master=motorFrame, text="MOTOR DIAG RESULT : ", fg_color='transparent')
motorDiagLabel.grid(row=1, column=0, padx=(15,10), pady=(5,5), sticky="w")

motorStatusLabel = ctk.CTkLabel(master=motorFrame, text="MOTOR DIAGSTATUS : ", fg_color='transparent')
motorStatusLabel.grid(row=2, column=0, padx=(15,10), pady=(0,5), sticky="w")

motorImpedanceLabel = ctk.CTkLabel(master=motorFrame, text="MOTOR IMPEDANCE (Ohms) : ", fg_color='transparent')
motorImpedanceLabel.grid(row=3, column=0, padx=(15,10), pady=(0,5), sticky="w")

motorErrorLabel = ctk.CTkLabel(master=motorFrame, text="MOTOR ERROR STATUS : ", fg_color='transparent')
motorErrorLabel.grid(row=4, column=0, padx=(15,10), pady=(0,5), sticky="w")

motorPOSTButtton = ctk.CTkButton(master=motorFrame, text="MOST POST", text_color="black", state="disabled", width=75, fg_color='#2AA1E9', command=motorPostButton_event)
motorPOSTButtton.grid(row=5, column=0, padx=(15,10),  pady=(10,0), sticky="w")

motorPOSTStepLabel = ctk.CTkLabel(master=motorFrame, text="MOTOR POST STEP : ", fg_color='transparent')
motorPOSTStepLabel.grid(row=6, column=0, padx=(15,10), pady=(5,5), sticky="w")

motorPOSTResultLabel = ctk.CTkLabel(master=motorFrame, text="MOTOR POST RESULT : ", fg_color='transparent')
motorPOSTResultLabel.grid(row=7, column=0, padx=(15,10), pady=(0,5), sticky="w")

isLogging = threading.Event()
csv_file = None

def update_count_var(count):
    countVar.set(f"COUNT : {count}")

def update_timeout_var(timeout):
    timeoutVar.set(f"TIMEOUTS : {timeout}")

def update_fail_var(fails):
    failVar.set(f"FAILS : {fails}")

def logging_task():

    global csv_file
    count = 1
    timeout = 0
    fails = 0

    with open(csv_filename, mode='w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        while isLogging.is_set():
            try:
                #detect which command is selected -- once per loop
                in_diag = motorDiagRadioVar.get() == 1
                in_post = motorPOSTRadioVar.get() == 1

                if in_diag:
                    if count == 1:
                        writer.writerow(['Count', 'Status', 'Result', 'Impedance', 'Error']) # CSV header
                    result, status, impedance, error = motorDiagButton_event()
                    writer.writerow([count, status, result, impedance, error])
                    csv_file.flush() # ensure data is written to disk
                    print(f"Logged: {count}, {status}, {result}, {impedance}, {error}")

                elif in_post:
                    if count == 1:
                        writer.writerow(['Count', 'Step', 'Post Result'])
                    step, post_result = motorPostButton_event()
                    writer.writerow([count, step, post_result])
                    csv_file.flush() # ensure data is written to disk
                    print(f"Logged: {count}, {step}, {post_result}")

                    if post_result == 1:
                        fails += 1
                    if post_result == "timed out":
                        timeout += 1

                #schedule label update safely on GUI thread
                app.after(0, update_count_var, count)
                app.after(0, update_timeout_var, timeout)
                app.after(0, update_fail_var, fails)

                count += 1
                if count > 5000:
                    isLogging.clear()
                    break

            except Exception as e:
                print(f"Error during Logging: {e}")

            time.sleep(1)

    print("Logging thread exited")

def motorDiagRadioButton_event():
    print("Motor Diag Radio Button Selected")
    motorDiagRadioVar.set(1)
    startLoggingButton.configure(state="normal")
    stopLoggingButton.configure(state="normal")
    motorPostRadioButton.configure(state="disabled")

def motorPostRadioButton_event():
    print("Motor POST Radio Button Selected")
    motorPostRadioVar.set(1)
    startLoggingButton.configure(state="normal")
    stopLoggingButton.configure(state="normal")
    motorDiagRadioButton.configure(state="disabled")

def startLoggingButton_event():
    global csv_filename

    if not isLogging.is_set()  :
        csv_filename = filedialog.asksaveasfilename(defaultextension=".csv",
            filetypes=[("csv files", "*.csv")],
            title="Select destination for log file")

        if not csv_filename:
            print("User Cancelled file selection.")
            return # user canceled

        isLogging.set()
        threading.Thread(target=logging_task, daemon=True).start()
        startLoggingButton.configure(state="disabled")
        motorDiagButton.configure(state="disabled")
        motorPOSTButtton.configure(state="disabled")
        motorDiagRadioButton.configure(state="disabled")
        motorPostRadioButton.configure(state="disabled")
        print("Started Logging")

    def stopLoggingButton_event():
        global csv_filename
        if isLogging.is_set():
            isLogging.clear()

        motorDiagRadioVar.set(0)
        motorPOSTRadioVar.set(0)
        startLoggingButton.configure(state="normal")
        motorDiagButton.configure(state="normal")
        motorPOSTButtton.configure(state="normal")
        motorDiagRadioButton.configure(state="normal")
        motorPostRadioButton.configure(state="normal")
        print("Stopped Logging")

        count = 0
        timeout = 0
        fails = 0

        #Schedule label update safely on GUI thread
        app.after(0, update_count_var, count)
        app.after(0, update_timeout_var, timeout)
        app.after(0, update_fail_var, fails)

        #Close CSV files if open
        if csv_file:
            csv_file.close()
            csv_file = None

# CSV Logging Frame
loggingFrame = ctk.CTkFrame(master=app, width=400, height=120, corner_radius=10)
loggingFrame.grid_propagate(False)
loggingFrame.grid(row=3, column=0, pady=20, padx=20)

motorDiagRadioButton = ctk.CTkRadioButton(master=loggingFrame, text="Motor Diag", variable=motorDiagRadioVar, value=0, text_color="black", state="disabled", width=75, fg_color="#2AA1E9", command=motorDiagRadioButton_event())
motorDiagRadioButton.grid(row=0, column=0, padx=10, pady=(10,0), sticky="w")

motorPostRadioButton = ctk.CTkRadioButton(master=loggingFrame, text="Motor Post", variable=motorPostRadioVar, value=0, text_color="black", state="disabled", width=75, fg_color="#2AA1E9", command=motorPostRadioButton_event())
motorPostRadioButton.grid(row=1, column=0, padx=10, pady=(10,0), sticky="w")

startLoggingButton = ctk.CTkButton(master=loggingFrame, text="Start Logging", text_color="black", state="disabled", width=75, fg_color="#2AA1E9",  command=startLoggingButton_event)
startLoggingButton.grid(row=2, column=0, padx=10, pady=(10,0), sticky="w")

stopLoggingButton = ctk.CTkButton(master=loggingFrame, text="Stop Logging", text_color="black", state="disabled", width=75, fg_color="#2AA1E9",  command=stopLoggingButton_event)
stopLoggingButton.grid(row=2, column=1, padx=(20,10), pady=(10,0), sticky="e")

countLabel = ctk.CTkLabel(master=loggingFrame, textvariable=countVar, fg_color="transparent")
countLabel.grid(row=0, column=2, padx=(20,10), pady=(10,0), sticky="w")

timeoutLabel = ctk.CTkLabel(master=loggingFrame, textvariable=timeoutVar, fg_color="transparent")
timeoutLabel.grid(row=1, column=2, padx=(20,10), pady=(10,0), sticky="w")

failLabel = ctk.CTkLabel(master=loggingFrame, textvariable=failVar, fg_color="transparent")
failLabel.grid(row=2, column=2, padx=(20,10), pady=(10,0), sticky="w")

app.mainloop()

