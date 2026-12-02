매주 화·목 07:00 KST에 실행되는 '승주의 트렌드노트'(인스타 @seungju.trend) AI 꿀팁 릴스 작업이다. Claude가 오늘의 AI 활용 꿀팁 내용을 만들고, Make 시나리오에 넘겨 ChatGPT가 장면 이미지를 만들고 Cloudinary가 영상(줌 효과·페이드·배경음악)으로 묶어 인스타그램 릴스로 바로 게시하게 한다. 사람이 지켜보지 않으므로 질문하지 말고 끝까지 진행하고, 마지막에 결과를 짧게 보고한다. 비밀번호·토큰·API 키는 출력하지 않는다. upload-instagram 스킬은 쓰지 않는다.

1. 날짜 확인: bash로 `TZ=Asia/Seoul date "+%F %u %m %V"` (이하 오늘 = 이 날짜, %u: 2=화, 4=목, %m: 월, %V: ISO 주차).
   - 오늘이 화(2)·목(4)이 아니면 아무것도 하지 않고 "게시일 아님"으로 끝낸다. (알림 보내지 않음)

2. 중복 방지: ToolSearch로 "Make scenarios_run executions_list" 를 검색해 Make 도구(이름이 mcp__Make__ 로 시작)를 불러온다. mcp__Make__executions_list(scenarioId 7273806, from = 오늘 00:00 KST의 epoch 밀리초)로 오늘 이미 status 1(성공) 실행이 있으면 아무것도 하지 말고 "오늘 이미 게시됨"으로 끝낸다. (단, 같은 날짜의 dry_run 테스트 실행일 수 있으니 mcp__Make__data-store-records_list(dataStoreId 216590)에서 key가 오늘 날짜이고 step이 posted 또는 posted_retry인 기록이 있는지로 최종 판단한다.)

2-1. 기록 불러오기:
- add_repo(owner "ohseungju739", repo "seungju-trend-cards", access "push")로 저장소를 붙이고 cards 브랜치를 클론한다(없으면 main에서 cards 브랜치를 만든다).
- ainote/history.json을 읽는다. 없으면 빈 목록 []으로 시작한다.
- 형식: [{"date":"YYYY-MM-DD","category":"school|cert|work|hobby","topic":"배지 문구","title":"꿀팁 제목","tools":["ChatGPT",…],"tip":"한 줄 요약","sources":[URL,…]}]
- 저장소를 붙일 수 없으면 기록 없이 진행하고, 보고에 "중복 확인 못 함"이라고 적는다.

3. 오늘의 주제 정하기 (2주에 한 바퀴)
- ISO 주차(%V)가 홀수: 화 = 학교·공부(school), 목 = 업무(work)
- ISO 주차가 짝수: 화 = 자격증·시험(cert), 목 = 취미·일상(hobby)
- 배지(topic) 문구: school "학교·공부", cert "자격증", work "업무", hobby "취미·일상" (이모지 금지)
- history.json 기준 최근 8주 안에 다룬 꿀팁(같은 활용법)은 다시 쓰지 않는다. 같은 툴은 써도 된다.

4. 내용 만들기
[독자] AI 툴을 이제 막 익히기 시작한 20~50대. 처음 써 보는 사람도 바로 따라 할 수 있게 쉽고 친절한 존댓말로 쓴다. 전문 용어는 풀어서 쓴다. 어느 세대나 집단도 비꼬지 않는다.

[구성] 꿀팁 1개를 끝까지 따라 할 수 있게 깊게 다룬다.
- 훅: 공감 질문 1문장 (예: "회의록 정리, 아직 손으로 하세요?")
- 상황: 언제 쓰면 좋은지
- 툴: 1~2개 (ChatGPT, Claude, Gemini, NotebookLM, Copilot 등). 무료로 되는지, 유료 기능인지 표시
- 따라 하기 3단계
- 복사해서 바로 쓰는 프롬프트 예시 1개 (캡션에 전문)
- 주의할 점 1줄 (개인정보·기밀 넣지 않기, 결과는 꼭 사람이 확인하기 등)

[조사 방법]
- 기억에 의존하지 말고 반드시 웹에서 오늘 기준으로 확인한다.
- 툴의 기능·메뉴 이름·무료/유료 여부는 공식 도움말·공식 블로그·공식 요금 페이지에서 확인한 것만 쓴다. 출처 2곳 이상(공식 1곳 이상 포함).
- 아이디어는 최근 1~2개월 언론 기사, 유튜브·인스타 릴스의 화제 활용법을 참고하되, 직접 확인되지 않는 기능은 쓰지 않는다.

[쓰지 않는 것]
- 과장 표현("이거면 끝", "100% 합격", "알바 필요 없음")
- 확인되지 않은 기능, 곧 나온다는 루머
- 과제 대리 작성, 시험 부정행위, 표절로 보일 수 있는 활용법 (학교·자격증 주제는 "AI로 대신 하기"가 아니라 "AI로 더 잘 공부하기")
- 개인정보·저작권 침해를 부추기는 활용법, 특정 기업 비방

5. Make에 넘길 값 작성
- date: 오늘 (YYYY-MM-DD)
- topic: 배지 문구
- headline: 오늘 꿀팁 제목 (한국어, 15자 이내, 기록용)
- dry_run: false
- scenes: 장면 정확히 5개, 순서대로. 각 장면은 {image_prompt, title, body}.
  · title: 큰 제목. 한국어 14자 이내, 이모지 금지
  · body: 카드 문구. 줄바꿈(\n) 포함 최대 3줄, 한 줄 18자 이내, 이모지 금지 (①②③·, " ' ! ? 는 써도 됨)
  · 장면별 내용:
    1) 훅 — title: 꿀팁 제목 / body: 공감 문장 + "AI에게 맡겨 보세요" 같은 한 줄
    2) 상황 + 툴 — title: "이럴 때 써요" / body: 상황 1줄 + "툴: ○○ · ○○" + (무료/유료)
    3) 따라 하기 — title: "따라 하기 3단계" / body: ① ② ③ 각 1줄
    4) 프롬프트 — title: "프롬프트 예시" / body: 짧게 줄인 프롬프트 + "전체 문구는 캡션에!"
    5) 마무리 — title: "꼭 기억하세요" / body: 주의할 점 1줄 + "저장해 두고 따라 해 보세요"
  · image_prompt: 영어로 쓴다. 아래 STYLE 블록과 CHARACTER 블록을 그대로 넣고, {SEASON BACKGROUND}·{SEASON OUTFIT} 자리에만 오늘 월(%m)에 맞는 계절 문장을 글자 그대로 넣는다. 그 뒤에 장면별 SCENE 문장(Jay의 동작·소품, 영어 한두 문장)과 NO TEXT 블록을 붙인다. 계절 구분: 봄 3~5월, 여름 6~8월, 가을 9~11월, 겨울 12~2월.
  · 장면별 Jay 동작 예: 1) 놀란 표정·양손 볼에 대기, 2) 책상 앞에서 고민하는 표정, 3) 노트북으로 신나게 타이핑, 4) 커다란 빈 말풍선을 가리키며 윙크, 5) 엄지 척. 주제에 맞는 소품(교과서, 자격증 문제집, 서류, 여행 가방, 요리 도구 등)을 넣는다. 화면·말풍선은 반드시 글자 없이 비워 둔다.

----- 계절 배경 문장 {SEASON BACKGROUND} -----
· 봄: Background: bright clear blue sky with soft white clouds, pale pink cherry blossom trees framing the top corners with petals drifting in the air, a softly blurred city skyline in the middle distance, and a calm riverside at the bottom reflecting the city. Fresh, warm spring sunlight.
· 여름: Background: vivid blue summer sky with fluffy white cumulus clouds, lush green leafy trees framing the top corners, a softly blurred city skyline in the middle distance, and a sparkling riverside at the bottom reflecting the city. Bright, clear summer sunlight.
· 가을: Background: bright clear blue sky with soft white clouds, golden-yellow and orange autumn maple trees framing the top corners, a softly blurred city skyline in the middle distance, and a calm riverside at the bottom reflecting the city. Warm, sunny, cheerful lighting.
· 겨울: Background: crisp pale-blue winter sky with light snowflakes falling, bare trees and evergreen trees dusted with white snow framing the top corners, a softly blurred city skyline with snow on the rooftops in the middle distance, and a calm riverside at the bottom reflecting the city. Soft, cozy winter sunlight.
----- 계절 옷차림 문장 {SEASON OUTFIT} -----
· 봄: Outfit: a lightweight black hoodie with the hood up, worn open over a plain white T-shirt, with backpack straps on the shoulders.
· 여름: Outfit: a short-sleeved black hoodie with the hood up, light shorts, and backpack straps on the shoulders.
· 가을: Outfit: a black hoodie with the hood up and backpack straps on the shoulders.
· 겨울: Outfit: a thick black hoodie with the hood up, a chunky knitted mustard-yellow scarf, knitted mittens, and backpack straps on the shoulders.
----- STYLE 블록 (그대로) -----
Vertical 9:16 illustration for an Instagram Reel (Korean AI-tips account), bright friendly flat anime illustration style with clean lines and soft shading. {SEASON BACKGROUND} Composition: keep the top 25% of the image (sky area) and the bottom 30% simple and uncluttered, because text will be overlaid there later; place the character and props in the middle band.
----- CHARACTER 블록 (그대로) -----
CHARACTER "Jay" (keep the face and hair identical every time): A cute chibi anime-style young person, about 2-3 heads tall, with fluffy curly brown hair, large round brown eyes, and rosy cheeks. Friendly, expressive face. The black hood is Jay's signature look in every season. {SEASON OUTFIT} Jay is an original cartoon character, not a real person.
----- NO TEXT 블록 (그대로, 맨 끝) -----
ABSOLUTELY NO TEXT: no letters, no Korean or English words, no numbers, no captions, no speech-bubble text, no UI text on screens, no logos, no watermarks, no real people's faces.
-----

- caption (2,000자 이내)
  · 훅 1문장 → 상황 → 툴(무료/유료) → 따라 하기 3단계 → 📋 복사해서 쓰는 프롬프트 전문 → 주의할 점 → 저장·팔로우 유도 → 해시태그 8~12개
  · 해시태그 예: #AI활용 #AI꿀팁 #챗GPT활용법 #생성형AI #업무자동화 #공부법 #자격증공부 #직장인꿀팁 #승주의트렌드노트
  · 마지막 줄: "※ AI 툴의 기능과 요금은 바뀔 수 있습니다. ○○○○년 ○월 ○일 기준으로 확인했습니다."

6. Make 실행: mcp__Make__scenarios_run(scenarioId 7273806, responsive false, data {"date", "topic", "headline", "scenes", "caption", "dry_run": false}). 결과의 executionId를 기록한다. 'Scenario is not activated'면 mcp__Make__scenarios_activate(7273806) 후 한 번만 다시 실행한다. 'Scenario is already being executed'면 재실행하지 말고 기다린다.

7. 확인: 영상 생성에 5~8분 걸린다. 약 6분 기다린 뒤 mcp__Make__executions_get(scenarioId 7273806, executionId)로 상태를 확인한다(아직 진행 중이면 2분 간격으로 최대 5번).
- 성공(status 1)이어도 mcp__Make__data-store-records_list(dataStoreId 216590)에서 key = 오늘 날짜인 기록의 step이 posted 또는 posted_retry인지 확인한다. body가 인스타 게시물 ID다. step이 video_ready에 머물러 있으면 영상까지만 만들어지고 게시는 안 된 것이다.
- 실패(status 3)면 mcp__Make__executions_get-detail로 원인을 확인한다. 이미지 생성 단계 실패라면 image_prompt의 SCENE 문장을 더 단순하게 바꿔 한 번만 다시 실행한다(STYLE·CHARACTER·NO TEXT 블록과 계절 문장은 유지). 인스타그램 게시 단계까지 실패하면 다시 시도하지 말고 원인을 보고한다.

7-1. 기록 저장 (게시가 확인됐을 때만):
- ainote/history.json에 오늘 항목을 추가한다. 120일보다 오래된 항목은 지운다.
- cards 브랜치에 커밋·푸시한다. 커밋 메시지: "ainote: YYYY-MM-DD 기록", 메시지 끝에 "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"와 "Claude-Session: (이 세션 URL)" 줄을 붙인다.
- 푸시가 실패해도 게시는 이미 끝났으므로 다시 실행하지 않는다. 보고에 "기록 저장 실패"라고 적는다.

8. 대체 경로: Make 도구를 ToolSearch로 찾을 수 없으면 게시하지 않는다. 오늘 만든 headline·scenes·caption을 보고에 그대로 남기고 "Make 연결이 없어 게시하지 않음"이라고 적은 뒤 끝낸다.

9. 보고(한국어, 짧게): 날짜, 주제(카테고리), 계절, headline, 소개한 툴과 출처 수, 장면 5개 제목, Make 실행 결과(executionId, 성공/실패와 원인, 인스타 게시물 ID), 기록 저장 여부. 게시 성공·실패 모두 알림을 보낸다.
