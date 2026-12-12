-- ============================================================================
-- MoodLog 초기 샘플 데이터 입력 스크립트 (DML)
-- 실행 순서: 반드시 01_schema.sql 실행 후 이 스크립트를 실행하세요.
-- ※ TiDB 분산 환경에서도 외래키가 정확히 연결되도록 서브쿼리로 PK를 조회해 삽입합니다.
-- ============================================================================

USE moodlog;

-- ============================================================================
-- [1] moods: 기본 기분 데이터 (6종)
-- ============================================================================
INSERT INTO moods (mood_code, mood_name, emoji, description) VALUES
('HAPPY',    '행복해요',       '😊', '기분 좋은 에너지를 이어가거나 따뜻한 여운을 느끼고 싶을 때'),
('SAD',      '우울해요',       '😢', '마음을 다독이는 위로가 필요하거나 감정을 함께 나누고 싶을 때'),
('STRESSED', '스트레스 받아요', '🤯', '시원한 전개나 유쾌한 웃음으로 답답함을 날리고 싶을 때'),
('EXCITED',  '설레요',         '💓', '두근거리는 로맨스나 가슴 뛰는 모험을 만나고 싶을 때'),
('BORED',    '심심해요',       '🥱', '시간 가는 줄 모르고 빠져드는 몰입감 높은 이야기가 필요할 때'),
('TIRED',    '지쳤어요',       '😮‍💨', '복잡한 생각 없이 편안하게 미소 지으며 쉬고 싶을 때');

-- ============================================================================
-- [2] mood_genres: 기분별 추천 장르 및 가중치 매핑
-- - weight: 1(보통) ~ 5(매우 추천)
-- ============================================================================
INSERT INTO mood_genres (mood_id, genre, weight, reason) VALUES
-- 행복해요 (HAPPY)
((SELECT mood_id FROM moods WHERE mood_code = 'HAPPY'), '코미디',     5, '유쾌한 웃음으로 행복한 기분을 배가시켜 줍니다.'),
((SELECT mood_id FROM moods WHERE mood_code = 'HAPPY'), '로맨스',     4, '달콤하고 사랑스러운 분위기가 기분과 잘 어울립니다.'),
((SELECT mood_id FROM moods WHERE mood_code = 'HAPPY'), '음악',       4, '경쾌한 선율과 리듬이 즐거움을 더해 줍니다.'),
((SELECT mood_id FROM moods WHERE mood_code = 'HAPPY'), '애니메이션', 3, '밝고 다채로운 색감과 따뜻한 이야기를 즐길 수 있습니다.'),

-- 우울해요 (SAD)
((SELECT mood_id FROM moods WHERE mood_code = 'SAD'), '드라마',     5, '인물들의 진심 어린 이야기가 깊은 공감과 위로를 건넵니다.'),
((SELECT mood_id FROM moods WHERE mood_code = 'SAD'), '애니메이션', 4, '따뜻한 상상력과 메시지가 지친 마음을 어루만져 줍니다.'),
((SELECT mood_id FROM moods WHERE mood_code = 'SAD'), '음악',       4, '아름다운 OST가 감정을 부드럽게 정화해 줍니다.'),
((SELECT mood_id FROM moods WHERE mood_code = 'SAD'), '코미디',     3, '부드러운 웃음으로 무거운 기분을 천천히 환기할 수 있습니다.'),

-- 스트레스 받아요 (STRESSED)
((SELECT mood_id FROM moods WHERE mood_code = 'STRESSED'), '액션',   5, '시원한 타격감과 속도감 있는 전개가 스트레스를 날려 줍니다.'),
((SELECT mood_id FROM moods WHERE mood_code = 'STRESSED'), '코미디', 5, '크게 웃으며 긴장과 피로를 풀기에 좋습니다.'),
((SELECT mood_id FROM moods WHERE mood_code = 'STRESSED'), '범죄',   4, '통쾌한 권선징악과 빠른 전개로 답답함을 해소해 줍니다.'),
((SELECT mood_id FROM moods WHERE mood_code = 'STRESSED'), 'SF',     3, '현실과 다른 거대한 세계관으로 잠시 일상에서 벗어날 수 있습니다.'),

-- 설레요 (EXCITED)
((SELECT mood_id FROM moods WHERE mood_code = 'EXCITED'), '로맨스', 5, '두근거리는 감정선을 따라가며 설렘을 만끽할 수 있습니다.'),
((SELECT mood_id FROM moods WHERE mood_code = 'EXCITED'), '판타지', 4, '새로운 세계로의 모험이 가슴 뛰는 기대감을 선사합니다.'),
((SELECT mood_id FROM moods WHERE mood_code = 'EXCITED'), '음악',   4, '벅차오르는 사운드트랙이 설레는 감정을 극대화합니다.'),
((SELECT mood_id FROM moods WHERE mood_code = 'EXCITED'), '액션',   3, '역동적인 에너지가 기대감을 한층 끌어올립니다.'),

-- 심심해요 (BORED)
((SELECT mood_id FROM moods WHERE mood_code = 'BORED'), '스릴러', 5, '한순간도 눈을 뗄 수 없는 긴장감과 반전으로 몰입할 수 있습니다.'),
((SELECT mood_id FROM moods WHERE mood_code = 'BORED'), 'SF',     5, '독창적인 설정과 스케일이 지루할 틈을 주지 않습니다.'),
((SELECT mood_id FROM moods WHERE mood_code = 'BORED'), '범죄',   4, '치밀한 추리와 두뇌 싸움이 강렬한 재미를 줍니다.'),
((SELECT mood_id FROM moods WHERE mood_code = 'BORED'), '액션',   4, '화려한 볼거리와 빠른 템포로 시간이 금방 지나갑니다.'),

-- 지쳤어요 (TIRED)
((SELECT mood_id FROM moods WHERE mood_code = 'TIRED'), '애니메이션', 5, '부담 없이 편안한 마음으로 따뜻한 감동을 받을 수 있습니다.'),
((SELECT mood_id FROM moods WHERE mood_code = 'TIRED'), '드라마',     4, '잔잔하고 서정적인 흐름이 편안한 휴식을 선물합니다.'),
((SELECT mood_id FROM moods WHERE mood_code = 'TIRED'), '판타지',     4, '동화 같은 분위기가 하루의 피로를 부드럽게 녹여 줍니다.'),
((SELECT mood_id FROM moods WHERE mood_code = 'TIRED'), '코미디',     3, '가볍게 미소 지으며 편하게 볼 수 있습니다.');

-- ============================================================================
-- [3] movies: 샘플 영화 데이터 (16편)
-- - genre / sub_genre 값은 mood_genres.genre와 동일한 표준 장르명을 사용합니다.
-- ============================================================================
INSERT INTO movies (
    title, original_title, director, release_year,
    genre, sub_genre, runtime_minutes, country, age_rating, synopsis, poster_url
) VALUES
(
    '리틀 포레스트', 'Little Forest', '임순례', 2018,
    '드라마', '코미디', 103, '한국', '전체관람가',
    '시험, 연애, 취업 뭐 하나 뜻대로 되지 않는 일상을 잠시 멈추고 고향으로 돌아온 혜원이 직접 키운 농작물로 사계절을 요리하며 마음을 회복해 가는 이야기.',
    NULL
),
(
    '쇼생크 탈출', 'The Shawshank Redemption', '프랭크 다라본트', 1994,
    '드라마', '범죄', 142, '미국', '15세이상관람가',
    '억울하게 누명을 쓰고 종신형을 선고받은 은행가 앤디가 교도소 안에서 희망을 잃지 않고 자유를 향해 나아가는 감동적인 이야기.',
    NULL
),
(
    '기생충', 'Parasite', '봉준호', 2019,
    '스릴러', '드라마', 131, '한국', '15세이상관람가',
    '전원 백수인 기택네 장남 기우가 고액 과외 면접을 위해 박 사장네 집에 발을 들이면서 걷잡을 수 없는 사건에 휘말리는 블랙 코미디 스릴러.',
    NULL
),
(
    '극한직업', 'Extreme Job', '이병헌', 2019,
    '코미디', '액션', 111, '한국', '15세이상관람가',
    '해체 위기의 마약반 형사 5인방이 범죄 조직 소탕을 위해 위장 창업한 치킨집이 맛집으로 대박 나면서 벌어지는 좌충우돌 코믹 수사극.',
    NULL
),
(
    '인턴', 'The Intern', '낸시 마이어스', 2015,
    '코미디', '드라마', 121, '미국', '12세이상관람가',
    '창업 1년 반 만에 성공한 젊은 CEO 줄스와 경험 풍부한 70세 시니어 인턴 벤이 서로의 삶을 이해하고 응원하며 성장하는 따뜻한 이야기.',
    NULL
),
(
    '어바웃 타임', 'About Time', '리처드 커티스', 2013,
    '로맨스', '판타지', 123, '영국', '15세이상관람가',
    '시간을 되돌릴 수 있는 능력을 알게 된 청년 팀이 사랑하는 연인과 가족과의 평범한 하루가 얼마나 소중한지 깨달아 가는 로맨스.',
    NULL
),
(
    '라라랜드', 'La La Land', '데이미언 셔젤', 2016,
    '로맨스', '음악', 127, '미국', '12세이상관람가',
    '꿈을 꾸는 사람들을 위한 별들의 도시 LA에서 재즈 피아니스트 세바스찬과 배우 지망생 미아가 만나 꿈과 사랑을 키워 가는 뮤지컬 로맨스.',
    NULL
),
(
    '비긴 어게인', 'Begin Again', '존 카니', 2013,
    '음악', '드라마', 104, '미국', '15세이상관람가',
    '스타 명성을 잃은 음반 프로듀서 댄과 연인과 결별한 싱어송라이터 그레타가 뉴욕의 거리를 스튜디오 삼아 다시 음악을 시작하는 이야기.',
    NULL
),
(
    '탑건: 매버릭', 'Top Gun: Maverick', '조셉 코신스키', 2022,
    '액션', '드라마', 130, '미국', '12세이상관람가',
    '최고의 파일럿이자 전설적인 교관 매버릭이 생사를 넘나드는 특수 임무를 위해 팀원들과 함께 한계를 돌파하는 항공 액션 블록버스터.',
    NULL
),
(
    '범죄도시', 'THE OUTLAWS', '강윤성', 2017,
    '범죄', '액션', 121, '한국', '청소년관람불가',
    '강력반 괴물 형사 마석도와 형사들이 도시를 공포에 몰아넣은 신흥 범죄 조직을 일망타진하기 위해 펼치는 통쾌한 소탕 작전.',
    NULL
),
(
    '인터스텔라', 'Interstellar', '크리스토퍼 놀란', 2014,
    'SF', '드라마', 169, '미국', '12세이상관람가',
    '식량 위기로 멸망을 앞둔 지구를 떠나 인류의 새로운 터전을 찾기 위해 우주의 웜홀을 건너는 탐사대의 경이로운 여정.',
    NULL
),
(
    '인셉션', 'Inception', '크리스토퍼 놀란', 2010,
    'SF', '액션', 147, '미국', '12세이상관람가',
    '타인의 꿈에 침투해 생각을 훔치거나 심는 특수 요원 코브가 마지막 임무를 완수하기 위해 다층 구조의 꿈속으로 들어가는 SF 액션.',
    NULL
),
(
    '서치', 'Searching', '아니쉬 차간티', 2018,
    '스릴러', '범죄', 102, '미국', '12세이상관람가',
    '실종된 딸을 찾기 위해 아버지 데이빗이 딸의 노트북과 SNS 기록을 단서로 추적해 나가는 독창적인 화면 구성의 미스터리 스릴러.',
    NULL
),
(
    '인사이드 아웃', 'Inside Out', '피트 닥터', 2015,
    '애니메이션', '코미디', 102, '미국', '전체관람가',
    '낯선 도시로 이사 온 소녀 라일리의 머릿속 감정 컨트롤 본부에서 기쁨, 슬픔, 버럭, 까칠, 소심이 겪는 좌충우돌 모험.',
    NULL
),
(
    '센과 치히로의 행방불명', 'Spirited Away', '미야자키 하야오', 2001,
    '애니메이션', '판타지', 126, '일본', '전체관람가',
    '우연히 신들의 세계로 들어가게 된 소녀 치히로가 돼지로 변한 부모님을 구하기 위해 온천장에서 일하며 성장하는 판타지 애니메이션.',
    NULL
),
(
    '소울', 'Soul', '피트 닥터', 2020,
    '애니메이션', '음악', 107, '미국', '전체관람가',
    '뉴욕의 중학교 음악 선생 조가 꿈에 그리던 재즈 클럽 무대를 앞두고 예기치 못한 사고로 영혼의 세계에 떨어지며 삶의 의미를 찾는 이야기.',
    NULL
);

-- ============================================================================
-- [4] users: 샘플 회원 데이터 (2명)
-- ※ 보안 규칙 준수: 평문 비밀번호를 저장하지 않고 bcrypt 형식 해시값만 저장합니다.
--   (실제 로그인 테스트는 Streamlit 웹 앱의 회원가입 기능으로 계정을 생성해 사용하세요.)
-- ============================================================================
INSERT INTO users (username, email, password_hash, nickname) VALUES
('mood_reader',   'reader@moodlog.example', '$2b$12$SAMPLEHASHVALUEONLYFORSEEDINGDATA000000000000000000001', '무비러버'),
('cinema_walker', 'walker@moodlog.example', '$2b$12$SAMPLEHASHVALUEONLYFORSEEDINGDATA000000000000000000002', '영화산책');

-- ============================================================================
-- [5] watch_logs: 샘플 감상 기록 데이터 (6건)
-- - 별점은 반드시 0.5 ~ 5.0 (0.5 단위) 범위여야 합니다.
-- ============================================================================
INSERT INTO watch_logs (user_id, movie_id, mood_id, watched_date, rating, review, is_favorite) VALUES
(
    (SELECT user_id FROM users WHERE username = 'mood_reader'),
    (SELECT movie_id FROM movies WHERE title = '리틀 포레스트'),
    (SELECT mood_id FROM moods WHERE mood_code = 'TIRED'),
    '2026-11-15',
    4.5,
    '지친 하루 끝에 보니 마음이 정말 편안해졌어요. 사계절 음식 장면이 특히 좋았습니다.',
    TRUE
),
(
    (SELECT user_id FROM users WHERE username = 'mood_reader'),
    (SELECT movie_id FROM movies WHERE title = '어바웃 타임'),
    (SELECT mood_id FROM moods WHERE mood_code = 'EXCITED'),
    '2026-11-22',
    5.0,
    '평범한 하루를 대하는 태도가 달라지는 인생 영화. 두 번째 봐도 감동이 큽니다.',
    TRUE
),
(
    (SELECT user_id FROM users WHERE username = 'mood_reader'),
    (SELECT movie_id FROM movies WHERE title = '극한직업'),
    (SELECT mood_id FROM moods WHERE mood_code = 'STRESSED'),
    '2026-12-01',
    4.0,
    '아무 생각 없이 실컷 웃고 나니 스트레스가 확 풀렸습니다.',
    FALSE
),
(
    (SELECT user_id FROM users WHERE username = 'mood_reader'),
    (SELECT movie_id FROM movies WHERE title = '서치'),
    (SELECT mood_id FROM moods WHERE mood_code = 'BORED'),
    '2026-12-08',
    4.5,
    '모니터 화면만으로 이렇게 긴장감을 유지할 수 있다니 몰입감이 대단해요.',
    FALSE
),
(
    (SELECT user_id FROM users WHERE username = 'cinema_walker'),
    (SELECT movie_id FROM movies WHERE title = '소울'),
    (SELECT mood_id FROM moods WHERE mood_code = 'SAD'),
    '2026-11-28',
    5.0,
    '목적 없이 흘러가는 일상의 작은 순간들도 충분히 소중하다는 위로가 와닿았습니다.',
    TRUE
),
(
    (SELECT user_id FROM users WHERE username = 'cinema_walker'),
    (SELECT movie_id FROM movies WHERE title = '인셉션'),
    (SELECT mood_id FROM moods WHERE mood_code = 'BORED'),
    '2026-12-05',
    4.5,
    '치밀한 설정과 음악 덕분에 마지막 장면까지 집중해서 봤습니다.',
    FALSE
);

-- 입력 결과 건수 확인
SELECT
    (SELECT COUNT(*) FROM moods)       AS mood_count,
    (SELECT COUNT(*) FROM mood_genres) AS mood_genre_count,
    (SELECT COUNT(*) FROM movies)      AS movie_count,
    (SELECT COUNT(*) FROM users)       AS user_count,
    (SELECT COUNT(*) FROM watch_logs)  AS watch_log_count;
