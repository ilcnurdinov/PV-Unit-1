import time
import random
import json
import paho.mqtt.client as mqtt


THINGSBOARD_HOST = "localhost"
THINGSBOARD_PORT = 1883
ACCESS_TOKEN = "bgzo1Bwc0mFFB5J0e6x7"

 
SEND_INTERVAL_SEC = 3   
 

state = {
    "temp_supply": 18.0,     
    "temp_outdoor": 5.0,     
    "setpoint": 22.0,        
    "fan_supply_rpm": 1450,  
    "fan_exhaust_rpm": 1400, 
    "filter_dp": 50.0,       
    "damper_pos": 60.0,      
    "valve_heat_pos": 40.0,  
    "valve_cool_pos": 0.0,   
    "humidity": 45.0,        
    "status": "RUN",         
    "alarm": False,
    "filter_clogged": False,
}
 
FILTER_DP_ALARM_THRESHOLD = 180.0  
FILTER_DP_GROWTH_PER_TICK = 0.15   
 
 
def step_physics():
   
 
   
    state["temp_outdoor"] += random.uniform(-0.3, 0.3)
    state["temp_outdoor"] = max(-20, min(35, state["temp_outdoor"]))
 
    
    
    error = state["setpoint"] - state["temp_supply"]
    state["temp_supply"] += error * 0.15 + random.uniform(-0.1, 0.1)
 
   
    if error > 0.5:
        state["valve_heat_pos"] = min(100, state["valve_heat_pos"] + 5)
        state["valve_cool_pos"] = max(0, state["valve_cool_pos"] - 5)
    elif error < -0.5:
        state["valve_cool_pos"] = min(100, state["valve_cool_pos"] + 5)
        state["valve_heat_pos"] = max(0, state["valve_heat_pos"] - 5)
    else:
      
        state["valve_heat_pos"] += random.uniform(-1, 1)
        state["valve_cool_pos"] += random.uniform(-1, 1)
 
   
    if state["status"] == "RUN":
        state["filter_dp"] += FILTER_DP_GROWTH_PER_TICK + random.uniform(-0.02, 0.05)
 
    state["filter_clogged"] = state["filter_dp"] >= FILTER_DP_ALARM_THRESHOLD
 
    
    if state["status"] == "RUN" and not state["alarm"]:
        state["fan_supply_rpm"] = 1450 + random.uniform(-15, 15)
        state["fan_exhaust_rpm"] = 1400 + random.uniform(-15, 15)
    else:
        state["fan_supply_rpm"] = 0
        state["fan_exhaust_rpm"] = 0
 
    
    state["humidity"] += random.uniform(-0.5, 0.5)
    state["humidity"] = max(20, min(80, state["humidity"]))
 
   
    state["damper_pos"] += random.uniform(-1, 1)
    state["damper_pos"] = max(0, min(100, state["damper_pos"]))
 
    
    state["alarm"] = state["filter_clogged"]
    if state["alarm"]:
        state["status"] = "STOP"
 
   
    if state["filter_dp"] >= FILTER_DP_ALARM_THRESHOLD and random.random() < 0.02:
        state["filter_dp"] = 40.0
        state["alarm"] = False
        state["status"] = "RUN"
 
 
def build_payload():
    return {
        "temp_supply": round(state["temp_supply"], 2),
        "temp_outdoor": round(state["temp_outdoor"], 2),
        "setpoint": state["setpoint"],
        "fan_supply_rpm": round(state["fan_supply_rpm"]),
        "fan_exhaust_rpm": round(state["fan_exhaust_rpm"]),
        "filter_dp": round(state["filter_dp"], 1),
        "damper_pos": round(state["damper_pos"], 1),
        "valve_heat_pos": round(state["valve_heat_pos"], 1),
        "valve_cool_pos": round(state["valve_cool_pos"], 1),
        "humidity": round(state["humidity"], 1),
        "status": state["status"],
        "alarm": state["alarm"],
        "filter_clogged": state["filter_clogged"],
    }
 
 
def main():
    client = mqtt.Client()
    client.username_pw_set(ACCESS_TOKEN)  
    client.connect(THINGSBOARD_HOST, THINGSBOARD_PORT, keepalive=60)
    client.loop_start()
 
    print("Эмулятор запущен. Отправка данных в ThingsBoard...")
    try:
        while True:
            step_physics()
            payload = build_payload()
            client.publish("v1/devices/me/telemetry", json.dumps(payload), qos=1)
            print(payload)
            time.sleep(SEND_INTERVAL_SEC)
    except KeyboardInterrupt:
        print("Остановлено пользователем.")
    finally:
        client.loop_stop()
        client.disconnect()
 
 
if __name__ == "__main__":
    main()
 