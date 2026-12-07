export type Dialect='sixian'|'hailu'|'dapu'|'sihai'
export type Page='dashboard'|'lessons'|'quiz'|'roleplay'
export interface Lesson {id:number; title:string; category:string; dialect:Dialect; hanzi:string; pinyin:string; mandarin:string; culture:string; duration:string}
export interface Card {id:number;hanzi:string;pinyin:string;mandarin:string;dialect:Dialect}
export interface Progress {date:string;seconds:number;goal_seconds:number;listening:number;speaking:number;streak:number;cards:Card[]}
export interface Question {id:number;dialect:Dialect;prompt:string;audio_text:string;options:string[];answer:number;explanation:string}
export interface QuizResult {score:number;correct:number;total:number;details:{question_id:number;correct:boolean;answer:number;explanation:string;prompt:string}[]}
export interface RoleplayResult {encouragement:string;polished_hakka_hanzi:string;polished_hakka_pinyin:string;ai_reply_hanzi:string;ai_reply_pinyin:string;ai_reply_mandarin:string}

