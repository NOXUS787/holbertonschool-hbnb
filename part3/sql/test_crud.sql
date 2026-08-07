PRAGMA foreign_keys = ON;

-- Read initial users and amenities.
SELECT id, first_name, last_name, email, is_admin FROM users;
SELECT id, name FROM amenities;

-- Create a regular user.
INSERT INTO users (
    id,
    first_name,
    last_name,
    email,
    password,
    is_admin
) VALUES (
    '11111111-1111-4111-8111-111111111111',
    'Test',
    'User',
    'test@example.com',
    '$2b$12$KIXQsq3drMYw7H8jBlpZue7QXNpxH2uC9FPhkYoVBK8wXn6mNnB7W',
    0
);

-- Update that user.
UPDATE users
SET first_name = 'Updated'
WHERE id = '11111111-1111-4111-8111-111111111111';

-- Verify the update.
SELECT id, first_name, last_name, email
FROM users
WHERE id = '11111111-1111-4111-8111-111111111111';

-- Delete the test user.
DELETE FROM users
WHERE id = '11111111-1111-4111-8111-111111111111';
