import {useCallback,useEffect,useState} from 'react'
import {Bell,ChevronDown,Command,Eye,EyeOff,Keyboard,Search,Settings2} from 'lucide-react'
import Sidebar from './components/Sidebar'
import KeycapHint from './components/KeycapHint'
import Dashboard from './pages/Dashboard'
import Lessons from './pages/Lessons'
import Quiz from './pages/Quiz'
import Roleplay from './pages/Roleplay'
import {api} from './api/client'
import type {Card,Dialect,Lesson,Page,Progress} from './types'
import './styles.css'
const titles:Record<Page,string>={dashboard:'學習工作台',lessons:'雙欄會話學習',quiz:'電腦認證模擬',roleplay:'AI 情境對話'}
export default function App(){const [page,setPage]=useState<Page>('dashboard'),[dialect,setDialect]=useState<Dialect>('sixian'),[progress,setProgress]=useState<Progress|null>(null),[lessons,setLessons]=useState<Lesson[]>([]),[cards,setCards]=useState<Card[]>([]),[collapsed,setCollapsed]=useState(false),[blind,setBlind]=useState(false),[toast,setToast]=useState(''),[apiUp,setApiUp]=useState(true)
const refresh=useCallback(async()=>{try{const p=await api.progress();setProgress(p);setCards(p.cards);setApiUp(true)}catch{setApiUp(false)}},[])
useEffect(()=>{void refresh()},[refresh]);useEffect(()=>{api.lessons(dialect).then(setLessons).catch(()=>setLessons([]))},[dialect]);useEffect(()=>{if(!toast)return;const t=setTimeout(()=>setToast(''),2800);return()=>clearTimeout(t)},[toast])
const pin=async(l:Lesson)=>{try{const c=await api.addCard({hanzi:l.hanzi,pinyin:l.pinyin,mandarin:l.mandarin,dialect});setCards(v=>[c,...v]);setToast('已釘選到親子共學白板')}catch{setToast('釘選失敗，請確認 API 連線')}}
const remove=async(id:number)=>{try{await api.deleteCard(id);setCards(v=>v.filter(c=>c.id!==id));setToast('已從白板移除')}catch{setToast('移除失敗')}}
const track=async(seconds:number)=>{try{await api.track(seconds);await refresh()}catch{/* API offline */}}
useEffect(()=>{function handle(e:KeyboardEvent){const target=e.target as HTMLElement;if(['INPUT','TEXTAREA','SELECT'].includes(target?.tagName)||target?.isContentEditable)return;if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'){e.preventDefault();setPage('lessons');return}if(e.key.toLowerCase()==='b'){setBlind(v=>!v);setToast(blind?'字幕已顯示':'盲聽模式：字幕已隱藏');return}if(e.code==='Space'){e.preventDefault();if(!window.speechSynthesis)return;if(speechSynthesis.speaking&&!speechSynthesis.paused)speechSynthesis.pause();else if(speechSynthesis.paused)speechSynthesis.resume();else{const text=page==='lessons'?lessons[0]?.hanzi:'食飽吂？';if(text){const u=new SpeechSynthesisUtterance(text);u.lang='zh-TW';speechSynthesis.speak(u)}}}}window.addEventListener('keydown',handle);return()=>window.removeEventListener('keydown',handle)},[blind,page,lessons])
return <div className={`app-shell ${collapsed?'is-collapsed':''} ${blind?'blind-mode':''}`}><Sidebar page={page} setPage={setPage} dialect={dialect} setDialect={setDialect} progress={progress} collapsed={collapsed} onCollapse={()=>setCollapsed(v=>!v)}/><main className="main-area"><header className="topbar"><div className="crumb"><span>HakkaDesk</span><b>/</b><strong>{titles[page]}</strong></div><div className="top-actions"><div className="api-status"><span className={apiUp?'status-dot':'status-dot offline'}/>{apiUp?'資料已同步':'API 離線'}</div><button className="top-icon" title="鍵盤快捷鍵" onClick={()=>setToast('Space 播放・B 盲聽・1–4 測驗作答')}><Keyboard size={17}/></button><button className="top-icon" title="通知"><Bell size={17}/></button><div className="user-chip"><div className="user-avatar">學</div><span>我的學習</span><ChevronDown size={13}/></div></div></header><div className="workspace-scroll"><div className="workspace-content">{page==='dashboard'&&<Dashboard progress={progress} cards={cards} onDelete={remove} onNavigate={setPage}/ >}{page==='lessons'&&<Lessons lessons={lessons} dialect={dialect} onPin={pin}/ >}{page==='quiz'&&<Quiz dialect={dialect} onDone={track}/ >}{page==='roleplay'&&<Roleplay dialect={dialect} onDone={track}/ >}</div></div><div className="floating-shortcuts"><span><KeycapHint>SPACE</KeycapHint> 播放</span><span><KeycapHint>B</KeycapHint> {blind?'顯示字幕':'盲聽'}</span></div></main>{toast&&<div className="toast"><span className="toast-dot"/>{toast}</div>}</div>}

