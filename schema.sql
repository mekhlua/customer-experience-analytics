CREATE TABLE banks (
    id   NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR2(50) NOT NULL UNIQUE
);

CREATE TABLE reviews (
    id              NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    bank_id         NUMBER NOT NULL REFERENCES banks (id),
    review          VARCHAR2(4000 CHAR) NOT NULL,
    rating          NUMBER(1) NOT NULL CHECK (rating BETWEEN 1 AND 5),
    review_date     DATE NOT NULL,
    source          VARCHAR2(50) NOT NULL,
    sentiment_label VARCHAR2(20) NOT NULL,
    sentiment_score NUMBER
);
