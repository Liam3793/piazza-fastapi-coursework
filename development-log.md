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

29th November 2026 - Milestone 2 (Cont): Create Post - commit 4bdd763

 - Added POST /posts, requiring JWT Authorization
 - Added new PostTopic table so post can have one or more topics
 - Updated PostCreate: only the four prescribed topics, expires_at must have a timezone, 
   title, and body that are not blank or only spaces
 - Updated PostResponse: topics, status, likes, dislikes and comments
 - Added get_current_user Depdendency Injetion to security.py so the author comes from the token
 - Added rules.py with post_status (Live/Expired for the posts)
 - Added build_post_response helper function so get one post and browse can reuse it
 - Tested in SwaggerUI: 201 for a valid post, 201 for a post with Tech + Health (both saved),
   201 for ["Tech", "Tech"] (saved once), 422 for invalid topic, no timezone, blank title, expiry in the past
 - Checked post_topics in SQLite viewer: post 2 has two rows, post 3 only one Tech row

Reflections:
 - Used an additional PostTopic table so a post can have more than one topic; post_id + topic as the key stops the same topic being saved twice on one post
 - Decided adding post_topics, as putting all the topics in one text column like "Tech,Health", would result in tricky filtering. Also considered a separate table for topics plus an association table (with foreign keys forming a composite primary key) but it seemed verbose for 4 topics.
 - Used relationship() for topics, as they're added to a new post before it has a post_id
 - Used Literal over Enum (simpler for 4 fixed topics); not_blank check because min_length lets "   " through
 - SQLite drops timezones, so times saved in UTC and UTC added back in the response

 Sources: Week 3 Lab exereices and Homework/Weekend Activity and Week 4 lab exercies for security handling, ClaudeAI used as learning tool to help with debugging and explain error messages, post logic, explain new Python and Pydantic methods and SQLAlchemy concepts and relationships with newly brought in relations like PostTopic
 
  - SQLAlchemy docs, Basic Relationship Patterns: https://docs.sqlalchemy.org/en/20/orm/basic_relationships.html
 - Python docs, typing.Literal: https://docs.python.org/3/library/typing.html
 - Pydantic docs, AwareDatetime: https://docs.pydantic.dev/latest/api/types/
 - Pydantic docs, validators (field_validator): https://docs.pydantic.dev/latest/concepts/validators/


  -----------------------------------------------------------------------------------------


30th November (Milestone 2 Cont) - Retrieve One Post - Commit 5c8c9a9

 - Added GET /posts/{post_id} to get one post by its post_id
- Needs a valid token, used by (Depends(get_current_user)) Dependency Injection, otherwise 401 Unauthorized error
- Tested in SwaggerUI: 401 with no token, 200 for posts 1 and 3, 404 for post 4
   (post 3 is the last one, post 4 is the first that doesn't exist)
 - Add expiry check? brief requirws expired posts to still be readable

Sources Week 2 lab exercies, Homework and Weekend Activity (find one post by ID, 404 if missing ) and Week 4 Part 3Depends(get_current_user) ensures user still logged in otherwise will receive 401 Unauthorized error


  -----------------------------------------------------------------------------------------


30th November (Milestone2 Cont) -  Search Posts - Commit - 06e8135

- Added GET /posts to browse posts, needs a valid tolken (401 otherwise)
- Optional topic filter with use of Literals for prescribed topics and Live/Expired to     filter topic/ status or return all posts " | None = none" or returns 422 Unprocessable
- further use of build_post_response that builds each post's full response (topics, status, likes, comments) so it can be checked against the filters, same  as create post and get one post
- Tested in SwaggerUI: 401 Error with no token; no filters returns posts 1, 2, 3; 
 Tech returns posts 2 and 3;  Sport returns post 1
- Politics not in database returns [], no expired posts yet returns []; 
   Sport = post 1, Politics = [], Expired = [], Tech + Live = posts 2 and 3

Reflections
- Post 2 with Health and Tech topics appeared which accounts for posts having more than one prescribed topic
-  helper fucntion build_post_response looks up topics, reactions and comments and works out the status
fresh each time, so nothing is out of date. But that's several queries per post, and
browse runs it for every post, so it would get slow with lots of posts 
-  TODO for larger number of posts - SQL joins and loading for fewer queries
- Filtering is done in Python by looping through all posts; there is small number of test posts so far however as number of posts grows, need to find more efficient way. 
-  TODO researdch query filtering database. 

Sources: Week 3 Part 3 (get_courses, response_model=list), Week 4 Part 3 (get_current_user),
FastAPI docs Query Parameters - optional parameters (https://fastapi.tiangolo.com/tutorial/query-params/#optional-parameters),
Python docs typing.Literal, Claude (AI) for explaining the filter loop and test possible searches for posts,  used as learning tool and for help with debugging problems in code

  -----------------------------------------------------------------------------------------
30th November 2026 - Milestone 2 (Cont): Reactions


- Built on existing Reactions model, added PUT /posts/{post_id}/reaction so users can like or dislike a post,
requires needs a valid token for logged in users to do so
- Renamed reaction_type to value to match the brief's JSON {"value": "like"}
- ReactionCreate uses Literal["like", "dislike"] so different value return 422
- Checks happen in the brief's order: post doesn't exists =  404, post is expired = 409, reacting to your own post = 403 per brief requirements
- Had to delete piazza.db because I renamed reaction_type to value and create_all doesn't  change existing tables (the first time models.py wasn't saved, so I had to do it twice)
- Then re-registered two users to test reactions

- Sources: Week 3 and 4 labs, brief error code table (403 - not in labs), PUT and updating
an existing row were new, Python docs from typing import Literal.
Claude (AI): troubleshooting the 'value' error (unsaved models.py) and guiding the test steps in Swagger (FastAPI docs page)



  -----------------------------------------------------------------------------------------
30th November/1st December 2026 - Milestone 2 (Cont): Comments


- Built on existing comments model Added comments route with checks that users cannot comment on expired posts or posts that do not exist
- Added helper function build_comment_response so comment_time gets the UTC label back, same UTC handling
  as posts, so all timestamps in responses are consistently UTC per brief requirements
- Tested: Steve commented got 201, Katherine's commented on own post got 201, "  " got 422, missing post = 404, expired post 3: comment returned  409 and reaction = 409, ?status=Expired returned post 3
- Limitation of SQLite is that it can't store timezones, so times are saved as UTC and the UTC label gets added back when sending response back to the user. ia comment_time

Sources:  Week 3 and 4 labs, Claude for guiding through tests scenarios, helping understand errors in code, comment logic and explain UTC handling, SQLite docs (https://www.sqlite.org/lang_datefunc.html) also comnsulted for UTC handling

  -----------------------------------------------------------------------------------------
5th December 2026 - Milestone Complete - d01c295

 - Added GET /topics/{topic}/most-active endpoint which returns list containing either 
   0 or 1 posts that are live and have most Likes + Dislikes
 - Enforced brief rules re tie-break, namely recency in crated_time and lowest post_id
 - Tested various scenarios in Swagger: 
    tie broken by newest post, more reactions in older post beats newer post, changing a like to a dislike on same user still counts, empty topic returns [], logged out/no token returns 401 Unauthorised
 - Sources - Claude to explain errors help test scenarios in Swagger and troubleshoot. Week 3 and 4 labs used

 Reflections:

 Loop used to iterate over and filter posts, which works fine for an app of this size.
 However, filtering posts by querying the database instead of using loops may be better as the app and number of users/posts grows. As it stands, the app has to load every post and run queries for each one

  -----------------------------------------------------------------------------------------


 5th December 2026 - Tidy up - Commit 45fe17c

 - Moved app setup into create_app() in application.py, so tests can build their own app with a fresh test database
- Moved code into  routes  routers/auth.py (register, login) and routers/posts.py (posts, reactions, comments, most active), following Week 4 solution
- /health inside create_app() as it's about the app itself, not login
- main.py now just runs app = create_app(), so uvicorn main:app still works
- Re-tested all endpoints in Swagger: reaction tie broken by newest post with same "Politics" topic, older "Politics" post then became most active with more reactions, beating newer "Politics" post

  -----------------------------------------------------------------------------------------

8 December 2026 - Milestone 3 (Cont)  - Commit 4de00e1

- Began work on testing and organised into tests/api and tests/unit folders per brief requirements.
- created app_builder function to create fresh application for testing scenarios
- created client for fresh database for test scenarios
- Sources Week 3 and 4 labs and reference solution and Weekend Activity, AI to debug issues in code and testing. PyTest Docs o explain parameterized testing concept and conftext fixtured


Reflections:
- Refactored time handling to timezone-aware UTC as SQLite cannot store timezone labels.
Routes were stripping and reapplying UTC labels in various places.
added standard_utc to clock_utils.py  so stored times are labelled as UTC in one place
Follows the Week 3 convention that rules take timezone-aware UTC times.
- Scenario x4 users defined in dictionary in conftest.py and given to tests through a "users" fixture, rather than imported from conftest.py (which pytest research advises against).
- Split the incorrect-login test into two tests (unknown email, wrong password) for readability;
- the wrong-password (401) test checks registration succeeded (201) so it cannot pass for the wrong reason.

  https://docs.pytest.org/en/stable/how-to/fixtures.html
  https://docs.pytest.org/en/stable/example/parametrize.html
  https://docs.pytest.org/en/stable/reference/fixtures.html


---------------------------------------------------------------------------------------

9 December 2026 - Milestone 3 (Cont) - Commit 2a2bff0

- Refactored TC04 so Olga's Tech post has expiry timestamp and Nick/Mary creates Tech Post with expiry timestamp
- Began work on testing Required Piazza Scenarios, with approrpiate status codes per brief requirements.
- Added tech_posts, reactions, and comment fixtures in conftest to test scenarios Mary's created post and add further secnarip co verage, whilst adhering to DRY principle

---------------------------------------------------------------------------------------

10th December 2026 - Milestone 3 Complete - commit bc9015f

- Implemented fake clock to cotninue testing required Scenarios
- refactored endpoint parameters to include time Dependencies to test scenarios, so expiry
can be tested without waiting in real time
- Added further fixtures to avoid repeating set up for tests, whilst this appears to be
verbose, they each build up the steps in the tesr scenarios for Nestor's Health post.
- using plain JSON dictionaries for test data is fine for app of this scale with 4 users.
- for larger aplications schemas detailing posts and comements for test scenarios
could be a more sensible approach

Sources, AI used to help debug code when refactoring and troubleshoot clock issues, FastAPI, Testing Dependencies with Overrides: https://fastapi.tiangolo.com/advanced/testing-dependencies/


---------------------------------------------------------------------------------------
11 December - Milestone 3 (Cont) - Commit 7878238


- Refactored TC20 to include Nestor's Health post and the clock, advancing past the Health post's expiry as in TC17 and TC18. 
- TC17 checks Mary can't react to Nestor's expired post, TC18 checks it's still readable with her comment, and TC20 checks Mary's Tech post is still live and most active at the end of the test story scenario.
- Refactored the reaction rule (add, keep, update) out of the post_reactions route into rules.py as reaction_transition, so it can be unit tested without a database. 
- Added unit tests for the expiry boundary, ranking and reaction transitions.

Reflections: 
- considered building unit test data from SQLAlchemy models or schemas, or a hard-coded test database, but the rule functions only need plain values. 
- I kept test data to small inline dictionaries in each test so they're clear and can't affect each other; database behaviour is already covered by the API tests, which use an isolated temporary database.
- Area for improvement: storing reaction outcomes like "add" and statuses like "Expired" as an Enum instead of hard-coded strings.

---------------------------------------------------------------------------------------

12 December - Milestone 4 (Prep) - Commits 3a9915f, f5dadc8, b04e2e9

- Removed commented-out code and planning notes.
- database.py now reads the database location from DATABASE_URL, defaulting to piazza.db locally, so a container can store it on a volume.
- Simplified .gitignore to the files this project creates, including .env and SQLite databases.

---------------------------------------------------------------------------------------

12-13 December - Milestone 4: Docker - Commit eeb55e6

- Added a Dockerfile (Python 3.12 slim, packages installed before the code for caching), a .dockerignore that keeps .env, databases and .git out of the image, and a .env.example with placeholders.
- Built the image on the lab-5 VM, ran it with a piazza-data volume at /data, and tested it through the VM's IP.
- Pushed it to Docker Hub as lcost08/piazza-api:v1, replaced the container from the Docker Hub image, and Olga's post survived on the volume.

Reflections:
- A 422 from using "message" instead of "body" showed the validation works, and that I should check the schema first.

---------------------------------------------------------------------------------------

13 December - Milestone 5: Kubernetes manifests - Commit d13f140

- Added pvc.yaml (1 GB disk), deployment.yaml (one replica, Recreate, DATABASE_URL at /data, JWT key from a Secret) and service.yaml (LoadBalancer, port 80 to 8000), based on the Week 7 lab files.
- Added Docker run steps to the README.

Reflections:
- Chose Recreate because the disk can only attach to one node at a time.
- Removed the lab's runAsNonRoot setting because my image runs as root.

---------------------------------------------------------------------------------------

14 December - Milestone 5: GKE deployment and v2 - Commits 6b4bea6, 2dc7c92

- Created a one-node GKE cluster with gcloud, created the JWT Secret from the command line, and deployed the manifests.
- Created a post through the LoadBalancer IP, deleted the Pod, and the post survived on the PersistentVolumeClaim.
- Added a home page message for v2, pushed lcost08/piazza-api:v2, and updated the Deployment; the post survived again.
- Cleaned up the Deployment, Service, disk, Secret and cluster, and added Kubernetes steps to the README.

Reflections:
- The GKE Console no longer offered the lab's Standard cluster form, so I used an equivalent gcloud command.
- A 401 after the Pod replacement was an expired token, not lost data.