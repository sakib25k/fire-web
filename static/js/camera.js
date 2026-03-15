const video = document.getElementById('video');
const startBtn = document.getElementById('start-camera');
const stopBtn = document.getElementById('stop-camera');
const statusEl = document.getElementById('status');
const fireCountEl = document.getElementById('fireCount');
const detectionListEl = document.getElementById('detectionList');
let stream = null;
let detectionInterval = null;

startBtn.addEventListener('click', async () => {
    try {
        stream = await navigator.mediaDevices.getUserMedia({ video: true });
        video.srcObject = stream;
        startBtn.disabled = true;
        stopBtn.disabled = false;
        statusEl.textContent = '🟢 Camera Running';
        statusEl.classList.remove('inactive');
        statusEl.classList.add('active');
        console.log('Camera started');
        
        // Start detection
        startDetection();
    } catch (error) {
        console.error('Camera access denied or error:', error);
        alert('Camera permission required for live detection.');
    }
});

stopBtn.addEventListener('click', () => {
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        video.srcObject = null;
        startBtn.disabled = false;
        stopBtn.disabled = true;
        statusEl.textContent = '⚪ Camera Stopped';
        statusEl.classList.remove('active');
        statusEl.classList.add('inactive');
        console.log('Camera stopped');
        
        // Stop detection
        stopDetection();
    }
});

// Stop camera on page unload (e.g., back button)
window.addEventListener('beforeunload', () => {
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
    }
    stopDetection();
});

function startDetection() {
    detectionInterval = setInterval(async () => {
        if (!stream) return;
        
        // Capture frame
        const canvas = document.createElement('canvas');
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        const ctx = canvas.getContext('2d');
        ctx.drawImage(video, 0, 0);
        
        canvas.toBlob(async (blob) => {
            const formData = new FormData();
            formData.append('frame', blob, 'frame.jpg');
            
            try {
                const response = await fetch('/detect-frame', {
                    method: 'POST',
                    body: formData
                });
                const data = await response.json();
                
                updateDetections(data);
            } catch (error) {
                console.error('Detection error:', error);
            }
        }, 'image/jpeg');
    }, 1000); // Every 1 second
}

function stopDetection() {
    if (detectionInterval) {
        clearInterval(detectionInterval);
        detectionInterval = null;
    }
    fireCountEl.textContent = '0';
    detectionListEl.innerHTML = '<div style="color: #999; text-align: center;">No detections yet</div>';
}

function updateDetections(data) {
    fireCountEl.textContent = data.count;
    
    if (data.detections && data.detections.length > 0) {
        let html = '';
        data.detections.forEach(detection => {
            const modelClass = detection.model_class || 'Unknown';
            const confidence = detection.confidence || 0;
            html += `<div class="detection-item">
                <span class="class">${modelClass}</span><br/>
                <span class="confidence">Confidence: ${(confidence * 100).toFixed(1)}%</span>
            </div>`;
        });
        detectionListEl.innerHTML = html;
    } else {
        detectionListEl.innerHTML = '<div style="color: #999; text-align: center;">No detections yet</div>';
    }
}