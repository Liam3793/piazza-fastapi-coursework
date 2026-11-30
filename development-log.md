4th November 2026 - Milestone 1: Initial Project Set Up
 - Created Piazza coursework Repository, virtual environment, and initial project
    structure.
 - Created requirements.txt.
 - Created main.py with an initial Get FastAPI endpoint and successfully tested
 with SwaggerUI 
 - Created initial README.md
 - Committed and pushed Milestone 1 to github on 4/11/2026, with commit 9f3f4cc

--------------------------------------------------------------------------------------------

 8th/9th November 2026 - Milestone 2 (Start): Initial Database model set up
  - SetUp SQLAlchemy engine to configure Piazza database
  - Established four core Piazza relations (User, Post, Comment, Reaction) in models.py,
   to satisfy the requirements of the brief.
  - Implemented topics for Poltiics, Health, Sport, Tech to satisfy the requirements of the brief.
  - Implemented Unique Constraint (combined of user_id and post_id) to enforce rule of
    one reaction per user per post

    TODO implement SQLAlchemy Foreign Keys so relations can relate  to eachother other so users' comments and reactions are linked to their rerspective users and posts 

 Reflections (Models.py): 
  - Initially unsure if "author_id" was necessary in Post relation when earlier User table already had a "user_id". I kept both and gave different names appropriate to their context.
   - "user_id" relates to the user of Piazza; "author_id" relates to which user wrote the post. Foreign Keys need to be implememented to link the relations together.
  but they will be foreign keys to link the relations to eachother.
   - I initially set to Unique to True but later changed to False as one user can make multiple posts comments.  multiple users should be bale to comment on the same post
   - I opted to implement a combined UniqueConstraint (using "user_id" and "post_id") to Reactions relations to enforce the "one reaction, per post, per user" rule.
   - These distinctions are imperative to consider as opposed to adding constraints to every valid column / attribute. Doing so would prohibit certain behaviour such as users creating multiple posts, and multiple comments on the same post.

    Reflections (Schemas.py): TODO

     - Committed and pushed Milestone 1 to github on (8/9)/11/2026, with commit e71df5b


-------------------------------------------------------------------------------------------- reviewed relatrionships between users/posts/comments/reaction entities to maintain database integrity
- reviewed request and response schemas and removing uncessessary fields
- reviewed relations and implemented foreign keys to different relations
- implemented field restrictions for post title / post contents /  comment contents
15/11/2026

-------------------------------------------------------------------------------------------

28th November 2026 - Milestone 2 (Cont):Health Check and Register end points - commit 3fc9e38

 - Changed "/" demo to GET /health per brief
 - Added POST /auth/register
 - Added security.py to hash password
  - Adapted limits in models and schemas for values such as password
 - Added  email validation: email-validator(for checking emails) and pwdlib (for hashing passwords) to requirements.txt
 - tested in SwaggerUI: 201, for new user, 409 for duplicate email, 422 for a bad email
 - verified new user in piazza.db, namely id, user email and hashed password

 Reflections
 - 20 character password limit would have blocked example password in the brief (21 chars), so removed and kept min_length per Week 4 lab Part 1/ Part 2
  - removing passwords password_hash remains ensures only thre hash is stored in the database
 - App wouldn't start because ReactionResponse in schemas.py had Column(DateTime). Column is SQLAlchemy (models.py), not Pydantic (schemas.py). Changed it to post_id, likes and dislikes as the brief says the reaction endpoint returns the counts

 Sources: Claude to troubleshoot errors, explain password hasing, Week 3 and 4 labs, and piazza Coursework Brief

 ------------------------------------------------------------------------------------------
29th November 2026 - Milestone 2 (Cont): auth/login endpoint with JWT - commit 20bc8cf

- Added POST /auth/login
- Added create_access_token to security.py, tokens expire after 30 minutes
- Same JWT_SECRET is read from environment variable when app starts, not present in code
 or on GitHub
- Added UserLogin and TokenResponse to schemas.py 
- Added PyJWT to requirements.txt
- Tested endpoint in SaggerUI: 200 with a token for succesful login, 401 for incorrect psssword, 401 for unknown email

Reflections:
- Forgot password for first test user so able to successfully register a new user for testing
- Updated files not saved, so app kept running old code. As result got ImportError,
  then AttributeError untiul security.py and schemas.py were saved. 
- Got KeyError: 'JWT_SECRET' as I set it in a different terminal
- JWT_SECRET environment variable only exists in terminal when I ran export, so I need to set it each time in a new terminal before uvicorn runs
- TODO: comment code and add further exception handling to handle edge cases such as invalid token

Sources: Claude to troubleshoot and refresh understanding on JWT authentication, Piazza Course work Brief and Week 4 Part 2 largely referenced to add auth/login end point, generate JWT Secret

 ------------------------------------------------------------------------------------------

29th November 2026 - Milestone 2 (Cont): POST /posts create post pend point - commit 4bdd763

 - Added POST /posts, requiring JWT Authorization
 - Added new PostTopic table so post can have one or more topics
 - Updated PostCreate: only the four prescribed topics, expires_at must have a timezone, 
   title, and body that are not blank or only spaces
 - Updated PostResponse: topics, status, likes, dislikes and comments
 - Added get_current_user to security.py so the author comes from the token
 - Added rules.py with post_status (Live/Expired for the posts)
 - Added build_post_response so get one post and browse can reuse it
 - Tested in SwaggerUI: 201 for a valid post, 201 for a post with Tech + Health (both saved),
   201 for ["Tech", "Tech"] (saved once), 422 for invalid topic, no timezone, blank title, expiry in the past
 - Checked post_topics in SQLite viewer: post 2 has two rows, post 3 only one Tech row

Reflections:
 - Used an additional PostTopic table so a post can have more than one topic; post_id + topic as the key stops the same topic being saved twice on one post
 - Decided adding post_topics, as putting all the topics in one text column like "Tech,Health", would result in tricky filtering. Also considered a separate table for topics plus an association table (with foreign keys forming a composite primary key) but it seemed verbose for 4 topics.
 - Used relationship() for topics, as they're added to a new post before it has a post_id
 - Used Literal over Enum (simpler for 4 fixed topics); not_blank check because min_length lets "   " through
 - SQLite drops timezones, so times saved in UTC and UTC added back in the response

 Sources: Week 3 Lab exereices and Homework/Weekend Activity and Week 4 lab exercies for security handling, ClaudeAI used  to help with debugging and explain error messages, explain new Python and Pydantic methods and SQLAlchemy concepts, SQLALCHEMY docs( Basic Relationship Patterns), Python docs (Literal), Pydantic Docs (AwareDtetime, field validator)
  - SQLAlchemy docs, Basic Relationship Patterns: https://docs.sqlalchemy.org/en/20/orm/basic_relationships.html
 - Python docs, typing.Literal: https://docs.python.org/3/library/typing.html
 - Pydantic docs, AwareDatetime: https://docs.pydantic.dev/latest/api/types/
 - Pydantic docs, validators (field_validator): https://docs.pydantic.dev/latest/concepts/validators/

  -----------------------------------------------------------------------------------------
30th November (Milestone 2 Cont) - Commit 5c8c9a9

 - Added GET /posts/{post_id} to get one post by its post_id
- Needs a valid token (Depends(get_current_user)), otherwise 401 Unauthorized error
- Tested in SwaggerUI: 401 with no token, 200 for posts 1 and 3, 404 for post 4
   (post 3 is the last one, post 4 is the first that doesn't exist)
 - Add expiry check? brief requirws expired posts to still be readable

Sources Week 2 lab exercies, Homework and Weekend Activity (find one post by ID, 404 if missing ) and Week 4 Part 3Depends(get_current_user) ensures user still logged in otherwise will receive 401 Unauthorized error
  -----------------------------------------------------------------------------------------
30th November (Milestone2 Cont) - Commit - 06e8135

- Added GET /posts to browse posts, needs a valid tolken (401 otherwise)
- Optional topic filter with use of Literals for prescribed topics and Live/Expired to     filter topic/ status or return all posts " | None = none" or returns 422 Unprocessable
- further use of build_post_response that builds each post's full response (topics, status, likes, comments) so it can be checked against the filters, same  as create post and get one post
- Tested in SwaggerUI: 401 Error with no token; no filters returns posts 1, 2, 3; 
 Tech returns posts 2 and 3;  Sport returns post 1
- Politics not in database returns [], no expired posts yet returns []; 
   Sport = post 1, Politics = [], Expired = [], Tech + Live = posts 2 and 3

Reflections
- Post 2 with Health and Tech topics appeared which accounts for posts having more than one prescribed topic
-  build_post_response looks up topics, reactions and comments and works out the status
fresh each time, so nothing is out of date. But that's several queries per post, and
browse runs it for every post, so it would get slow with lots of posts 
-  TODO for larger number of posts - SQL joins and loading for fewer queries
- Filtering is done in Python by looping through all posts; there is small number of test posts so far however as number of posts grows, need to find more efficient way. 
-  TODO researdch query filtering database. 

Sources: Week 3 Part 3 (get_courses, response_model=list), Week 4 Part 3 (get_current_user),
FastAPI docs Query Parameters - optional parameters (https://fastapi.tiangolo.com/tutorial/query-params/#optional-parameters),
Python docs typing.Literal, Claude (AI) for explaining the filter loop and test possible searches for posts
