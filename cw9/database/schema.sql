CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS recipes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    cook_time INTEGER NOT NULL,
    FOREIGN KEY (user_id)
        REFERENCES users (id)
            ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS ingredients (
    recipe_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    amount REAL NOT NULL,
    unit TEXT NOT NULL,
    FOREIGN KEY (recipe_id)
        REFERENCES recipes (id)
            ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS steps (
    recipe_id INTEGER NOT NULL,
    desc TEXT NOT NULL,
    image_url TEXT,
    FOREIGN KEY (recipe_id)
        REFERENCES recipes (id)
            ON DELETE CASCADE
);