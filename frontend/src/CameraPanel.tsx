import { useEffect, useRef, useState } from 'react';
import { Camera, CameraOff, LoaderCircle } from 'lucide-react';
import './camera.css';

const API = import.meta.env.PROD ? '' : (import.meta.env.VITE_API_URL || 'http://localhost:8000');

export function CameraPanel() {
  const videoRef = useRef<HTMLVideoElement>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const timerRef = useRef<number | undefined>(undefined);
  const [running, setRunning] = useState(false);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<{category:string; confidence:number|null; inference_status:string; message?:string} | null>(null);
  const capture = async () => {
    const video = videoRef.current; if (!video || video.readyState < 2 || busy) return;
    const canvas = document.createElement('canvas'); canvas.width = video.videoWidth; canvas.height = video.videoHeight; canvas.getContext('2d')?.drawImage(video, 0, 0); setBusy(true);
    canvas.toBlob(async blob => { if (!blob) return setBusy(false); const form = new FormData(); form.append('file', blob, 'camera-frame.jpg'); try { const response = await fetch(`${API}/api/ai/predict`, { method: 'POST', body: form }); setResult(await response.json()); } catch { setResult({ category: 'Unknown', confidence: null, inference_status: 'network_error' }); } finally { setBusy(false); } }, 'image/jpeg', .86);
  };
  const stop = () => { if (timerRef.current) window.clearInterval(timerRef.current); streamRef.current?.getTracks().forEach(track => track.stop()); streamRef.current = null; setRunning(false); };
  const start = async () => { try { streamRef.current = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment', width: { ideal: 1280 }, height: { ideal: 720 } }, audio: false }); if (videoRef.current) videoRef.current.srcObject = streamRef.current; setRunning(true); timerRef.current = window.setInterval(capture, 2500); } catch { setResult({ category: 'Unknown', confidence: null, inference_status: 'camera_error', message: 'Camera permission or device unavailable.' }); } };
  useEffect(() => () => stop(), []);
  return <div className="camera-panel"><div className="camera-head"><div><p className="eyebrow">LIVE CAMERA / 2.5 SEC SAMPLE</p><b>Preview and classify camera frames</b></div>{running ? <button className="camera-btn off" onClick={stop}><CameraOff size={16}/> Stop</button> : <button className="camera-btn" onClick={start}><Camera size={16}/> Start camera</button>}</div><div className="camera-view">{running ? <video ref={videoRef} autoPlay muted playsInline/> : <div className="camera-placeholder"><Camera size={26}/><span>Camera is off</span></div>}{busy&&<div className="camera-loading"><LoaderCircle size={22}/></div>}</div>{result&&<div className="camera-result"><b>{result.category}</b><span>{result.confidence === null ? 'No calibrated confidence' : `${(result.confidence*100).toFixed(1)}% model score`}</span><small>{result.inference_status} · {result.message || 'Confirm before recording an assessment.'}</small></div>}<p className="camera-note">Frames are sampled and sent to the API; continuous video is not stored.</p></div>;
}
