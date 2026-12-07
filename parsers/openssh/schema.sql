-- T1: Received disconnect from <*>: <*>: Bye Bye [preauth]
-- kind: connection opened or closed
CREATE TABLE t_t1 (
  line_no INTEGER,
  "ip" VARCHAR,
  "value" BIGINT
);

-- T2: Failed password for <*> from <*> port <*> ssh2
-- kind: authentication failure
CREATE TABLE t_t2 (
  line_no INTEGER,
  "value" VARCHAR,
  "ip" VARCHAR,
  "port" INTEGER
);

-- T4: pam_unix(sshd:auth): check pass; user unknown
-- kind: authentication success
CREATE TABLE t_t4 (
  line_no INTEGER
);

-- T5: pam_unix(sshd:auth): authentication failure; logname= uid=<*> euid=<*> tty=ssh ruser= rhost=<*>
-- kind: authentication failure
CREATE TABLE t_t5 (
  line_no INTEGER,
  "value" BIGINT,
  "value_2" BIGINT,
  "value_3" VARCHAR
);

-- T6: reverse mapping checking getaddrinfo for <*> [<*>] failed - POSSIBLE BREAK-IN ATTEMPT!
-- kind: authentication failure
CREATE TABLE t_t6 (
  line_no INTEGER,
  "port" VARCHAR,
  "ip" VARCHAR
);

-- T7: error: Received disconnect from <*>: <*>: No more user authentication methods available. [preauth]
-- kind: connection opened or closed
CREATE TABLE t_t7 (
  line_no INTEGER,
  "ip" VARCHAR,
  "value" BIGINT
);

-- T8: Failed password for invalid user <*> from <*> port <*> ssh2
-- kind: authentication failure
CREATE TABLE t_t8 (
  line_no INTEGER,
  "user" VARCHAR,
  "ip" VARCHAR,
  "port" INTEGER
);

-- T9: Connection closed by <*> [preauth]
-- kind: connection opened or closed
CREATE TABLE t_t9 (
  line_no INTEGER,
  "ip" VARCHAR
);

-- T10: Invalid user <*> from <*>
-- kind: authentication failure
CREATE TABLE t_t10 (
  line_no INTEGER,
  "user" VARCHAR,
  "ip" VARCHAR
);

-- T11: input_userauth_request: invalid user <*> [preauth]
-- kind: authentication failure
CREATE TABLE t_t11 (
  line_no INTEGER,
  "user" VARCHAR
);

-- T12: Did not receive identification string from <*>
-- kind: authentication failure
CREATE TABLE t_t12 (
  line_no INTEGER,
  "ip" VARCHAR
);

-- T16: PAM service(sshd) ignoring max retries; <*> > <*>
-- kind: resource or capacity problem
CREATE TABLE t_t16 (
  line_no INTEGER,
  "value" BIGINT,
  "value_2" BIGINT
);

-- T17: Received disconnect from <*>: <*>: Closed due to user request. [preauth]
-- kind: connection opened or closed
CREATE TABLE t_t17 (
  line_no INTEGER,
  "ip" VARCHAR,
  "value" BIGINT
);

-- T18: PAM <*> more authentication failures; logname= uid=<*> euid=<*> tty=ssh ruser= rhost=<*>
-- kind: authentication failure
CREATE TABLE t_t18 (
  line_no INTEGER,
  "value" BIGINT,
  "value_2" BIGINT,
  "value_3" BIGINT,
  "user" VARCHAR
);

-- T20: Failed none for invalid user <*> from <*> port <*> ssh2
-- kind: authentication success
CREATE TABLE t_t20 (
  line_no INTEGER,
  "value" VARCHAR,
  "ip" VARCHAR,
  "port" INTEGER
);

-- T23: message repeated <*> times: [ Failed password for <*> from <*> port <*> ssh2]
-- kind: authentication failure
CREATE TABLE t_t23 (
  line_no INTEGER,
  "value" BIGINT,
  "value_2" VARCHAR,
  "ip" VARCHAR,
  "port" INTEGER
);

-- T24: Disconnecting: Too many authentication failures for root [preauth]
-- kind: authentication failure
CREATE TABLE t_t24 (
  line_no INTEGER
);

-- T25: error: Received disconnect from <*>: <*>: com.jcraft.jsch.JSchException: Auth fail [preauth]
-- kind: authentication failure
CREATE TABLE t_t25 (
  line_no INTEGER,
  "ip" VARCHAR,
  "value" BIGINT
);

-- T26: PAM 1 more authentication failure; logname= uid=0 euid=0 tty=ssh ruser= <*>
-- kind: authentication failure
CREATE TABLE t_t26 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T30: Accepted password for <*> from <*> port <*> ssh2
-- kind: authentication success
CREATE TABLE t_t30 (
  line_no INTEGER,
  "value" VARCHAR,
  "ip" VARCHAR,
  "value_2" BIGINT
);

-- T31: pam_unix(sshd:session): session opened for user <*> by (uid=<*>)
-- kind: connection opened or closed
CREATE TABLE t_t31 (
  line_no INTEGER,
  "user" VARCHAR,
  "value" BIGINT
);

-- T32: Received disconnect from <*>: <*>: disconnected by user
-- kind: connection opened or closed
CREATE TABLE t_t32 (
  line_no INTEGER,
  "ip" VARCHAR,
  "value" BIGINT
);

-- T33: pam_unix(sshd:session): session closed for user <*>
-- kind: connection opened or closed
CREATE TABLE t_t33 (
  line_no INTEGER,
  "user" VARCHAR
);

-- T34: Disconnecting: Too many authentication failures for admin [preauth]
-- kind: authentication failure
CREATE TABLE t_t34 (
  line_no INTEGER
);

-- T35: fatal: Write failed: Connection reset by peer [preauth]
-- kind: data block or file operation
CREATE TABLE t_t35 (
  line_no INTEGER
);
