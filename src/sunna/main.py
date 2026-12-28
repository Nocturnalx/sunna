from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Depends

from bleak import BleakScanner

import HueBLE

MIN_BRIGHTNESS = 0
MAX_BRIGHTNESS = 254

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Address of light to connect to
    address = "C9:B0:D8:DD:5A:2D"

    # Obtain the BLEDevice from bleak
    device = await BleakScanner.find_device_by_address(address)
    print(f"Device found: {device.name} ({device.address})")

    # Initialize the light object
    light = HueBLE.HueBleLight(device)
    # Optionally we could call connect but it will be called automatically
    # on the first request to the light. You might want to call this if
    # you want to subscribe to state changes without changing the lights state.
    await light.connect()
    await light.poll_state()
    print("Light connected")

    app.state.light = light

    yield

    await light.disconnect()
    print("Light disconnected")

app = FastAPI(lifespan=lifespan)

def get_light(request: Request) -> HueBLE.HueBleLight:
    return request.app.state.light


@app.post("/light/on")
async def turn_light_on(light: HueBLE.HueBleLight = Depends(get_light)):
    await light.set_power(True)
    return {"status": "on"}

@app.post("/light/off")
async def turn_light_off(light: HueBLE.HueBleLight = Depends(get_light)):
    await light.set_power(False)
    return {"status": "off"}

@app.post("/light/toggle")
async def toggle_light(light: HueBLE.HueBleLight = Depends(get_light)):
    state = light.power_state
    await light.set_power(not state)
    return {"status": "on" if not state else "off"}

@app.post("/light/brightness")
async def set_light_brightness(percent: int, light: HueBLE.HueBleLight = Depends(get_light)):
    if not percent or percent < 0 or percent > 100:
        return {"error": "Invalid brightness percentage. Must be between 0 and 100."}
    
    brightness = max(MIN_BRIGHTNESS, min(MAX_BRIGHTNESS, round(percent / 100 * MAX_BRIGHTNESS)))
    
    await light.set_brightness(brightness)
    return {"status": "brightness set"}

@app.post("/light/brightness/step")
async def increment_light_brightness(percent: int, light: HueBLE.HueBleLight = Depends(get_light)):
    if not percent or percent < -100 or percent > 100:
        return {"error": "Invalid brightness step. Must be between -100 and 100."}

    # step is a percentage, convert to brightness value
    step_value = round(percent / 100 * MAX_BRIGHTNESS)
    # cap around min and max brightness
    brightness = max(MIN_BRIGHTNESS, min(MAX_BRIGHTNESS, light.brightness + step_value))

    await light.set_brightness(brightness)

    return {"brightness": brightness}

@app.post("/light/temperature")
async def set_light_temperature(mireds: int | None = None, percent: int | None = None,
                                light: HueBLE.HueBleLight = Depends(get_light)):
    if mireds is not None and percent is not None:
        return {"error": "Provide exactly one of mireds or percent."}

    if mireds is not None:
        if mireds < 153 or mireds > 500:
            return {"error": "Invalid color temperature. Must be between 153 and 500 mireds."}
        temperature = mireds
    elif percent is not None:
        if percent < 0 or percent > 100:
            return {"error": "Invalid color temperature percentage. Must be between 0 and 100."}
        temperature = 153 + round(percent / 100 * (500 - 153))
    else:
        return {"error": "Provide exactly one of mireds or percent."}

    await light.set_colour_temp(temperature)
    return {"status": "color temperature set"}

@app.post("/light/temperature/step")
async def increment_light_temperature(percent: int, light: HueBLE.HueBleLight = Depends(get_light)):
    if not percent or percent < -100 or percent > 100:
        return {"error": "Invalid color temperature step. Must be between -100 and 100."}

    step_value = round(percent / 100 * (500 - 153))
    temperature = max(153, min(500, light.colour_temp + step_value))
    await light.set_colour_temp(temperature)
    return {"temperature": temperature}