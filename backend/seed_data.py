from sqlalchemy.orm import Session
from models import Lesson, QuizQuestion

DIALECTS = ["sixian", "hailu", "dapu", "sihai"]
LABELS = {"sixian":"四縣腔", "hailu":"海陸腔", "dapu":"大埔腔", "sihai":"四海話"}
BASE = [
 ("家庭親子", "食飽吂？", "siidˋ bauˋ mangˇ?", "吃飽了嗎？", "客家人常用問候關心家人近況。"),
 ("家庭親子", "𠊎兜共下來唱歌。", "ngaiˇ deuˊ kiung ha loiˇ chong goˊ.", "我們一起來唱歌。", "「共下」是一起的意思，適合親子共學。"),
 ("長輩問候", "阿姆，𠊎轉到屋下咧。", "aˊ meˊ, ngaiˇ zon doˋ vugˋ haˊ le.", "媽媽，我到家了。", "回家報平安的一句暖心問候。"),
 ("職場日常", "𠊎今晡日愛加班。", "ngaiˇ gimˊ budˋ ngidˋ oiˋ gaˊ banˊ.", "我今天要加班。", "「今晡日」是今天，「愛」在此表示要。"),
 ("職場日常", "請問這隻檔案做毋得傳分你無？", "qiangˋ munˇ liaˋ zaˋ tongˇ ngienˊ zoˋ mˇ dedˋ conˇ bunˊ ngiˇ moˇ?", "請問這個檔案可以傳給你嗎？", "練習客語職場溝通，也可換成更口語的說法。"),
 ("客家流行歌謠", "月光光，秀才郎。", "ngiedˋ gongˊ gongˊ, siu caiˇ longˇ.", "月亮亮亮，秀才郎。", "常見童謠開頭，適合和孩子輪流接唱。"),
 ("家庭親子", "細人仔，來去洗身。", "seˋ nginˇ eˋ, loiˇ hiˋ seˋ shinˊ.", "小朋友，來去洗澡。", "日常親子生活句，可練習邀請語氣。"),
 ("長輩問候", "阿公，食飯食飽吂？", "aˊ gungˊ, siidˋ pon siidˋ bauˋ mangˇ?", "阿公，吃飽飯了嗎？", "用飲食問候長輩是常見的生活情境。"),
 ("客家流行歌謠", "細妹仔，洗衫褲。", "se moi eˋ, seˋ samˊ fuˋ.", "姑娘，洗衣裳。", "傳統歌謠常以生活勞動入詞，可搭配節奏朗讀。"),
 ("職場日常", "等一下開會，記得帶筆記本。", "denˋ idˋ haˊ koi fi, kiˋ dedˋ daiˋ bitˋ kiˋ bunˋ.", "等一下開會，記得帶筆記本。", "用熟悉的工作情境建立客語表達習慣。"),
 ("家庭親子", "睡目前，𠊎講故事分你聽。", "soiˋ mugˋ cienˇ, ngaiˇ gongˋ guˋ suˋ bunˊ ngiˇ tangˊ.", "睡覺前，我說故事給你聽。", "睡前共讀時可以輪流替換故事主角。"),
 ("長輩問候", "好久無看著你，最近好無？", "hoˋ giuˋ moˇ konˋ doˋ ngiˇ, zuiˋ近 hoˋ moˇ?", "好久不見，最近好嗎？", "適合視訊或返鄉時開啟話題。"),
]
QUIZ = [
 ("聽到「食飽吂？」是在問什麼？", "食飽吂？", ["吃飽了嗎？", "要去哪裡？", "天氣如何？", "幾點下班？"], 0, "「食飽吂」是客家常見的關心問候。"),
 ("「今晡日」的意思是？", "𠊎今晡日愛加班。", ["明天", "昨天", "今天", "下星期"], 2, "「今晡日」表示今天。"),
 ("長輩說「共下來」，是在邀請你？", "共下來食飯。", ["一起來", "趕快走", "坐下來", "不要說"], 0, "「共下」有一起、共同的意思。"),
 ("「𠊎轉到屋下咧」最適合哪個情境？", "𠊎轉到屋下咧。", ["到家報平安", "餐廳點餐", "公司開會", "問路"], 0, "這句是告訴家人自己到家了。"),
 ("聽到「月光光，秀才郎」最可能是？", "月光光，秀才郎。", ["童謠歌謠", "工作報告", "交通公告", "購物清單"], 0, "這是熟悉的客家童謠句子。"),
 ("餐桌上問「食飽吂？」最可能表示？", "食飽吂？", ["關心對方", "催促工作", "詢問路線", "介紹歌曲"], 0, "生活中常用飲食問候表達關心。"),
]

def seed(db: Session):
    if not db.query(Lesson).first():
        for dialect in DIALECTS:
            for i, (category, hanzi, pinyin, mandarin, culture) in enumerate(BASE):
                db.add(Lesson(title=f"{LABELS[dialect]}・{category} {i+1:02d}", category=category, dialect=dialect, hanzi=hanzi, pinyin=pinyin, mandarin=mandarin, culture=culture))
    if not db.query(QuizQuestion).first():
        for dialect in DIALECTS:
            for prompt, audio, options, answer, explanation in QUIZ:
                db.add(QuizQuestion(dialect=dialect, prompt=prompt, audio_text=audio, options="|".join(options), answer=answer, explanation=explanation))
    db.commit()

