// helper to create colors
function pickColor(i) {
  const colors = ['#2f8bfd','#ff6b6b','#6f42c1','#00b894','#fdcb6e','#e17055','#0984e3','#00cec9'];
  return colors[i % colors.length];
}

function drawWaveform(values) {
  const canvas = document.getElementById("waveCanvas");
  canvas.width = canvas.clientWidth * window.devicePixelRatio;
  canvas.height = canvas.clientHeight * window.devicePixelRatio;
  const ctx = canvas.getContext("2d");
  ctx.scale(window.devicePixelRatio, window.devicePixelRatio);
  // clear
  ctx.clearRect(0,0,canvas.width,canvas.height);
  const w = canvas.clientWidth;
  const h = canvas.clientHeight;
  ctx.fillStyle = "#fff";
  ctx.fillRect(0,0,w,h);
  // draw line
  ctx.beginPath();
  ctx.moveTo(0, h/2);
  const n = values.length;
  for (let i=0;i<n;i++) {
    const x = (i / (n-1)) * w;
    const y = (1 - values[i]) * (h*0.9) + (h*0.05);
    if (i===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);
  }
  ctx.strokeStyle = '#2f8bfd';
  ctx.lineWidth = 1.5;
  ctx.stroke();
  // fill lower
  ctx.lineTo(w, h);
  ctx.lineTo(0, h);
  ctx.closePath();
  ctx.fillStyle = 'rgba(47,139,253,0.08)';
  ctx.fill();
}

function drawTimeline(diarization, duration) {
  const container = document.getElementById("timeline");
  container.innerHTML = "";
  if (!diarization || diarization.length === 0) {
    container.innerHTML = "<div style='padding:10px;color:#666'>No diarization segments</div>";
    return;
  }
  // compute left and width percentages and render segments
  diarization.forEach((seg, idx) => {
    const start = seg.start;
    const end = seg.end;
    const left = (start / duration) * 100;
    const width = ((end - start) / duration) * 100;
    const div = document.createElement("div");
    div.className = "speaker-seg";
    div.style.left = left + "%";
    div.style.width = Math.max(width, 1) + "%";
    div.style.background = pickColor(idx);
    div.textContent = seg.speaker;
    div.title = `${seg.speaker}: ${start.toFixed(2)}s → ${end.toFixed(2)}s`;
    container.appendChild(div);
  });
}

document.getElementById("uploadForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  document.getElementById("status").innerText = "Uploading and processing... (fast demo)";
  const formData = new FormData(e.target);

  try {
    const res = await fetch("/run", { method: "POST", body: formData });
    if (!res.ok) {
      const txt = await res.text();
      document.getElementById("status").innerText = "Error: " + txt;
      return;
    }
    const data = await res.json();
    document.getElementById("status").innerText = "Done";

    // show raw json
    document.getElementById("resultJson").textContent = JSON.stringify(data, null, 2);

    // show visuals
    document.getElementById("visuals").style.display = "block";
    // waveform
    if (data.waveform) {
      drawWaveform(data.waveform);
    }
    // timeline
    let duration = 0;
    if (data.stats && data.stats.mixture_duration) {
      duration = data.stats.mixture_duration;
    } else {
      // estimate from waveform length (if missing)
      duration = data.diarization && data.diarization.length ? data.diarization[data.diarization.length-1].end : 10;
    }
    drawTimeline(data.diarization, Math.max(duration, 0.0001));

    // durations list
    const durBox = document.getElementById("durations");
    durBox.innerHTML = "";
    const li1 = document.createElement("li");
    li1.textContent = `Mixture duration: ${Number(duration).toFixed(2)} s`;
    durBox.appendChild(li1);
    if (data.stats && data.stats.target_duration_estimate) {
      const li2 = document.createElement("li");
      li2.textContent = `Target duration (est): ${Number(data.stats.target_duration_estimate).toFixed(2)} s`;
      durBox.appendChild(li2);
    }

    // transcript
    document.getElementById("transcript").textContent = data.transcription || "";

    // show download
    document.getElementById("downloadBtn").style.display = "inline-block";
  } catch (err) {
    console.error(err);
    document.getElementById("status").innerText = "Processing failed: " + err.message;
  }
});
