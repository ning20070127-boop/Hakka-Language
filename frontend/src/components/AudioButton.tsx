import {useState} from 'react'
import {Pause,Play,Volume2} from 'lucide-react'
export default function AudioButton({text,rate=1,large=false}:{text:string;rate?:number;large?:boolean}){const [playing,setPlaying]=useState(false);function toggle(){if(!('speechSynthesis'in window))return;if(playing){speechSynthesis.cancel();setPlaying(false);return}speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(text);u.lang='zh-TW';u.rate=rate;u.onend=()=>setPlaying(false);setPlaying(true);speechSynthesis.speak(u)}return <button className={`audio-btn ${large?'audio-large':''}`} onClick={toggle} title="播放句子發音">{playing?<Pause size={large?20:16}/>:<Volume2 size={large?20:16}/>}<span>{playing?'停止':'聽發音'}</span><Play size={12} className="play-mini"/></button>}

