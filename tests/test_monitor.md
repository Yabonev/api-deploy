# API Monitor Test Cases

## Test Case 1: Monitor Server Startup
**Arrange:** 
- Ensure port 7000 is free
- Navigate to api-deploy directory

**Act:**
- Run `./start-monitor.sh`

**Assert:**
- Server starts on port 7000
- Browser can access http://localhost:7000
- Dashboard displays both APIs with status indicators

## Test Case 2: API Status Detection
**Arrange:**
- Monitor server is running
- Both APIs are initially stopped

**Act:**
- View the dashboard at http://localhost:7000

**Assert:**
- Text-to-SFX API shows "Offline" with red indicator
- Whisper Align API shows "Offline" with red indicator
- Start buttons are enabled, Stop/Restart buttons are disabled

## Test Case 3: Start API via Dashboard
**Arrange:**
- Monitor server is running
- Text-to-SFX API is stopped

**Act:**
- Click "Start" button for Text-to-SFX API

**Assert:**
- Log shows "Starting text-to-sfx API..."
- After 3 seconds, status changes to "Online" with green indicator
- Start button becomes disabled, Stop/Restart buttons become enabled
- API is accessible at http://localhost:9876

## Test Case 4: Stop API via Dashboard
**Arrange:**
- Monitor server is running
- Text-to-SFX API is running

**Act:**
- Click "Stop" button for Text-to-SFX API

**Assert:**
- Log shows "Stopping text-to-sfx API..."
- Status changes to "Offline" with red indicator
- Stop/Restart buttons become disabled, Start button becomes enabled
- API is no longer accessible at http://localhost:9876

## Test Case 5: Restart API via Dashboard
**Arrange:**
- Monitor server is running
- Whisper Align API is running

**Act:**
- Click "Restart" button for Whisper Align API

**Assert:**
- Log shows "Restarting whisper-align API..."
- API stops then starts again
- Status briefly shows offline then returns to online
- API remains accessible at http://localhost:8765

## Test Case 6: Automatic Status Refresh
**Arrange:**
- Monitor server is running
- Dashboard is open

**Act:**
- Manually start an API outside of the dashboard (via terminal)
- Wait 10 seconds

**Assert:**
- Dashboard automatically detects the running API
- Status indicator changes from red to green
- Button states update accordingly

## Manual Testing Instructions for Human

1. **Start the monitor:**
   ```bash
   cd /Users/yabo/Documents/Code/api-deploy
   ./start-monitor.sh
   ```

2. **Open dashboard:**
   - Navigate to http://localhost:7000 in your browser
   - Verify both API cards are visible

3. **Test controls:**
   - Try starting each API individually
   - Check that the APIs are actually running by visiting:
     - Text-to-SFX: http://localhost:9876
     - Whisper Align: http://localhost:8765/docs
   - Stop each API and verify they're no longer accessible
   - Test the restart functionality

4. **Check logs:**
   - Verify that logs appear in the log area for each action
   - Confirm timestamps are correct
   - Check that success/error messages have appropriate colors