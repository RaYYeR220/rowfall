-- T1: PacketResponder <*> for block blk_<*> terminating
-- kind: connection opened or closed
CREATE TABLE t_t1 (
  line_no INTEGER,
  "value" BIGINT,
  "block_id" VARCHAR
);

-- T2: BLOCK* NameSystem.addStoredBlock: blockMap updated: <*>:<*> is added to blk_<*> size <*>
-- kind: data block or file operation
CREATE TABLE t_t2 (
  line_no INTEGER,
  "ip" VARCHAR,
  "value" BIGINT,
  "block_id" VARCHAR,
  "bytes" BIGINT
);

-- T3: Receiving block <*> src: /<*>:<*> dest: /<*>:<*>
-- kind: data block or file operation
CREATE TABLE t_t3 (
  line_no INTEGER,
  "value" VARCHAR,
  "ip" VARCHAR,
  "value_2" BIGINT,
  "ip_2" VARCHAR,
  "value_3" BIGINT
);

-- T4: Received block <*> of size <*> from <*>
-- kind: data block or file operation
CREATE TABLE t_t4 (
  line_no INTEGER,
  "block_id" VARCHAR,
  "bytes" BIGINT,
  "ip" VARCHAR
);

-- T6: Deleting block <*> file <*>
-- kind: data block or file operation
CREATE TABLE t_t6 (
  line_no INTEGER,
  "block_id" VARCHAR,
  "path" VARCHAR
);

-- T7: BLOCK* NameSystem.delete: <*> is added to invalidSet of <*>:<*>
-- kind: data block or file operation
CREATE TABLE t_t7 (
  line_no INTEGER,
  "block_id" VARCHAR,
  "ip" VARCHAR,
  "value" BIGINT
);

-- T10: BLOCK* NameSystem.allocateBlock: <*> blk_<*>
-- kind: data block or file operation
CREATE TABLE t_t10 (
  line_no INTEGER,
  "user" VARCHAR,
  "value" BIGINT
);

-- T11: <*>:<*>:Got exception while serving blk_<*> to <*>
-- kind: exception or crash
CREATE TABLE t_t11 (
  line_no INTEGER,
  "ip" VARCHAR,
  "value" BIGINT,
  "value_2" BIGINT,
  "value_3" VARCHAR
);

-- T12: <*>:<*> Served block blk_<*> to <*>
-- kind: data block or file operation
CREATE TABLE t_t12 (
  line_no INTEGER,
  "ip" VARCHAR,
  "value" BIGINT,
  "block_id" VARCHAR,
  "ip_2" VARCHAR
);

-- T13: Verification succeeded for <*>
-- kind: authentication success
CREATE TABLE t_t13 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T15: <*>:<*> Starting thread to transfer block blk_<*> to <*>:<*>
-- kind: data block or file operation
CREATE TABLE t_t15 (
  line_no INTEGER,
  "ip" VARCHAR,
  "value" BIGINT,
  "block_id" VARCHAR,
  "ip_2" VARCHAR,
  "value_2" BIGINT
);

-- T16: BLOCK* ask <*>:<*> to delete <*>
-- kind: data block or file operation
CREATE TABLE t_t16 (
  line_no INTEGER,
  "ip" VARCHAR,
  "value" BIGINT,
  "block_id" VARCHAR
);

-- T17: Received block <*> src: /<*>:<*> dest: /<*>:<*> of size <*>
-- kind: data block or file operation
CREATE TABLE t_t17 (
  line_no INTEGER,
  "block_id" VARCHAR,
  "ip" VARCHAR,
  "bytes" BIGINT,
  "ip_2" VARCHAR,
  "bytes_2" BIGINT,
  "bytes_3" BIGINT
);

-- T18: BLOCK* ask <*>:<*> to replicate <*> to datanode(s) <*>:<*>
-- kind: routine information
CREATE TABLE t_t18 (
  line_no INTEGER,
  "ip" VARCHAR,
  "value" BIGINT,
  "value_2" VARCHAR,
  "ip_2" VARCHAR,
  "value_3" BIGINT
);
