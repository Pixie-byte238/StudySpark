const today = document.getElementById("today");
today.textContent = new Date().toLocaleDateString(undefined,{weekday:"short",month:"short",day:"numeric"});
let remaining = 25 * 60, interval = null;
const display = document.getElementById("timer-display");
const message = document.getElementById("timer-message");
function renderTimer(){
  display.textContent = `${String(Math.floor(remaining/60)).padStart(2,"0")}:${String(remaining%60).padStart(2,"0")}`;
}
document.getElementById("start-btn").addEventListener("click",()=>{
  if(interval !== null) return;
  message.textContent = "You're doing great. Keep your focus! 🌱";
  interval = setInterval(()=>{
    if(remaining > 0){ remaining--; renderTimer(); }
    else{
      clearInterval(interval); interval = null;
      message.textContent = "Focus session complete! Time for a little break. 🎉";
      alert("Well done! Your 25-minute study session is complete.");
    }
  },1000);
});
document.getElementById("pause-btn").addEventListener("click",()=>{
  clearInterval(interval); interval = null;
  message.textContent = "Timer paused. Resume whenever you're ready.";
});
document.getElementById("reset-btn").addEventListener("click",()=>{
  clearInterval(interval); interval = null; remaining = 25*60; renderTimer();
  message.textContent = "Timer reset. Ready for a fresh focus session?";
});
renderTimer();
