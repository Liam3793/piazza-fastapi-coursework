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