-- T1: Address change detected. Old: <*>:<*> New: <*>:<*>
-- kind: configuration or state change
CREATE TABLE t_t1 (
  line_no INTEGER,
  "version" VARCHAR,
  "value" BIGINT,
  "version_2" VARCHAR,
  "value_2" BIGINT
);

-- T2: Failed to renew lease for [<*>] for <*> seconds. Will retry shortly ...
-- kind: resource or capacity problem
CREATE TABLE t_t2 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" BIGINT
);

-- T3: Progress of TaskAttempt <*> is : <*>
-- kind: routine information
CREATE TABLE t_t3 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" VARCHAR
);

-- T4: ERROR IN CONTACTING RM.
-- kind: network or connection error
CREATE TABLE t_t4 (
  line_no INTEGER
);

-- T5: Retrying connect to server: <*>:<*>. Already tried <*> time(s); retry policy is RetryUpToMaximumCountWithFixedSleep(maxRetries=<*>, sleepTime=<*> MILLISECONDS)
-- kind: network or connection error
CREATE TABLE t_t5 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" BIGINT,
  "value_3" BIGINT,
  "value_4" BIGINT,
  "value_5" BIGINT
);

-- T6: Recalculating schedule, headroom=<memory:<*>, vCores:<*>>
-- kind: resource or capacity problem
CREATE TABLE t_t6 (
  line_no INTEGER,
  "bytes" BIGINT,
  "value" BIGINT
);

-- T7: Reduce slow start threshold not met. completedMapsForReduceSlowstart <*>
-- kind: resource or capacity problem
CREATE TABLE t_t7 (
  line_no INTEGER,
  "value" BIGINT
);

-- T8: Resolved <*> to /default-rack
-- kind: connection opened or closed
CREATE TABLE t_t8 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T9: <*> TaskAttempt Transitioned from NEW to UNASSIGNED
-- kind: configuration or state change
CREATE TABLE t_t9 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T10: getResources() for application_<*>: ask=<*> release= <*> newContainers=<*> finishedContainers=<*> resourcelimit=<memory:<*>, vCores:<*>> knownNMs=<*>
-- kind: resource or capacity problem
CREATE TABLE t_t10 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" BIGINT,
  "value_3" BIGINT,
  "value_4" BIGINT,
  "value_5" BIGINT,
  "bytes" BIGINT,
  "value_6" BIGINT,
  "value_7" BIGINT
);

-- T11: After Scheduling: PendingReds:<*> ScheduledMaps:<*> ScheduledReds:<*> AssignedMaps:<*> AssignedReds:<*> CompletedMaps:<*> CompletedReds:<*> ContAlloc:<*> ContRel:<*> HostLocal:<*> RackLocal:<*>
-- kind: resource or capacity problem
CREATE TABLE t_t11 (
  line_no INTEGER,
  "value" BIGINT,
  "value_2" BIGINT,
  "value_3" BIGINT,
  "value_4" BIGINT,
  "value_5" BIGINT,
  "value_6" BIGINT,
  "value_7" BIGINT,
  "value_8" BIGINT,
  "value_9" BIGINT,
  "value_10" BIGINT,
  "value_11" BIGINT
);

-- T12: <*> Task Transitioned from NEW to SCHEDULED
-- kind: routine information
CREATE TABLE t_t12 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T13: Got allocated containers <*>
-- kind: resource or capacity problem
CREATE TABLE t_t13 (
  line_no INTEGER,
  "value" BIGINT
);

-- T14: Assigned container <*> to <*>
-- kind: routine information
CREATE TABLE t_t14 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" VARCHAR
);

-- T15: <*> TaskAttempt Transitioned from UNASSIGNED to ASSIGNED
-- kind: configuration or state change
CREATE TABLE t_t15 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T16: Processing the event EventType: CONTAINER_REMOTE_LAUNCH for container <*> taskAttempt <*>
-- kind: connection opened or closed
CREATE TABLE t_t16 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" VARCHAR
);

-- T17: Launching <*>
-- kind: connection opened or closed
CREATE TABLE t_t17 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T18: Shuffle port returned by ContainerManager for <*> : <*>
-- kind: network or connection error
CREATE TABLE t_t18 (
  line_no INTEGER,
  "value" VARCHAR,
  "port" INTEGER
);

-- T19: <*> TaskAttempt Transitioned from ASSIGNED to RUNNING
-- kind: configuration or state change
CREATE TABLE t_t19 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T20: ATTEMPT_START <*>
-- kind: connection opened or closed
CREATE TABLE t_t20 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T21: <*> Task Transitioned from SCHEDULED to RUNNING
-- kind: configuration or state change
CREATE TABLE t_t21 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T22: Auth successful for <*> (auth:SIMPLE)
-- kind: authentication success
CREATE TABLE t_t22 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T23: JVM with ID : jvm_<*> asked for a task
-- kind: routine information
CREATE TABLE t_t23 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T24: JVM with ID: jvm_<*> given task: attempt_<*>
-- kind: authentication failure
CREATE TABLE t_t24 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" VARCHAR
);

-- T25: Opening proxy : <*>:<*>
-- kind: connection opened or closed
CREATE TABLE t_t25 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" BIGINT
);

-- T26: TaskAttempt: [<*>] using containerId: [<*> on NM: [<*>:<*>]
-- kind: routine information
CREATE TABLE t_t26 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" VARCHAR,
  "value_3" VARCHAR,
  "value_4" BIGINT
);

-- T27: Before Scheduling: PendingReds:<*> ScheduledMaps:<*> ScheduledReds:<*> AssignedMaps:<*> AssignedReds:<*> CompletedMaps:<*> CompletedReds:<*> ContAlloc:<*> ContRel:<*> HostLocal:<*> RackLocal:<*>
-- kind: resource or capacity problem
CREATE TABLE t_t27 (
  line_no INTEGER,
  "value" BIGINT,
  "value_2" BIGINT,
  "value_3" BIGINT,
  "value_4" BIGINT,
  "value_5" BIGINT,
  "value_6" BIGINT,
  "value_7" BIGINT,
  "value_8" BIGINT,
  "value_9" BIGINT,
  "value_10" BIGINT,
  "value_11" BIGINT
);

-- T28: Diagnostics report from attempt_<*>: Error: java.net.NoRouteToHostException: No Route to Host from <*>/<*> to <*>:<*> failed on socket timeout exception: java.net.NoRouteToHostException: No route to host: no further information; For more details see: http://wiki.apache.org/hadoop/NoRouteToHost
-- kind: routine information
CREATE TABLE t_t28 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" VARCHAR,
  "ip" VARCHAR,
  "value_3" VARCHAR,
  "value_4" BIGINT
);

-- T29: Default file system [hdfs://<*>:<*>]
-- kind: routine information
CREATE TABLE t_t29 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" BIGINT
);

-- T30: Processing the event EventType: CONTAINER_REMOTE_CLEANUP for container <*> taskAttempt <*>
-- kind: routine information
CREATE TABLE t_t30 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" VARCHAR
);

-- T31: KILLING <*>
-- kind: exception or crash
CREATE TABLE t_t31 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T32: Using callQueue class <*>
-- kind: routine information
CREATE TABLE t_t32 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T33: Starting Socket Reader #<*> for port <*>
-- kind: connection opened or closed
CREATE TABLE t_t33 (
  line_no INTEGER,
  "value" BIGINT,
  "port" INTEGER
);

-- T34: IPC Server Responder: starting
-- kind: routine information
CREATE TABLE t_t34 (
  line_no INTEGER
);

-- T35: IPC Server listener on <*>: starting
-- kind: routine information
CREATE TABLE t_t35 (
  line_no INTEGER,
  "ip" VARCHAR
);

-- T36: adding path spec: /mapreduce/*
-- kind: configuration or state change
CREATE TABLE t_t36 (
  line_no INTEGER
);

-- T37: Received completed container <*>
-- kind: connection opened or closed
CREATE TABLE t_t37 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T38: Task: attempt_<*> - exited : java.net.NoRouteToHostException: No Route to Host from <*>/<*> to <*>:<*> failed on socket timeout exception: java.net.NoRouteToHostException: No route to host: no further information; For more details see: http://wiki.apache.org/hadoop/NoRouteToHost
-- kind: exception or crash
CREATE TABLE t_t38 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" VARCHAR,
  "ip" VARCHAR,
  "value_3" VARCHAR,
  "value_4" BIGINT
);

-- T39: attempt_<*> TaskAttempt Transitioned from RUNNING to FAIL_CONTAINER_CLEANUP
-- kind: exception or crash
CREATE TABLE t_t39 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T40: attempt_<*> TaskAttempt Transitioned from FAIL_CONTAINER_CLEANUP to FAIL_TASK_CLEANUP
-- kind: exception or crash
CREATE TABLE t_t40 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T41: Processing the event EventType: TASK_ABORT
-- kind: exception or crash
CREATE TABLE t_t41 (
  line_no INTEGER
);

-- T42: Task cleanup failed for attempt <*>
-- kind: routine information
CREATE TABLE t_t42 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T43: attempt_<*> TaskAttempt Transitioned from FAIL_TASK_CLEANUP to FAILED
-- kind: exception or crash
CREATE TABLE t_t43 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T44: <*> failures on node <*>
-- kind: authentication failure
CREATE TABLE t_t44 (
  line_no INTEGER,
  "value" BIGINT,
  "value_2" VARCHAR
);

-- T45: Added <*> to list of failed maps
-- kind: configuration or state change
CREATE TABLE t_t45 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T46: Created MRAppMaster for application <*>
-- kind: routine information
CREATE TABLE t_t46 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T47: Executing with tokens:
-- kind: routine information
CREATE TABLE t_t47 (
  line_no INTEGER
);

-- T48: Kind: YARN_AM_RM_TOKEN, Service: , Ident: (appAttemptId { application_id { id: <*> cluster_timestamp: <*> } attemptId: <*> } keyId: <*>)
-- kind: routine information
CREATE TABLE t_t48 (
  line_no INTEGER,
  "value" BIGINT,
  "ts" VARCHAR,
  "value_2" BIGINT,
  "value_3" BIGINT
);

-- T49: Using mapred newApiCommitter.
-- kind: routine information
CREATE TABLE t_t49 (
  line_no INTEGER
);

-- T50: OutputCommitter set in config null
-- kind: configuration or state change
CREATE TABLE t_t50 (
  line_no INTEGER
);

-- T51: OutputCommitter is org.apache.hadoop.mapreduce.lib.output.FileOutputCommitter
-- kind: data block or file operation
CREATE TABLE t_t51 (
  line_no INTEGER
);

-- T52: Registering class <*> for class <*>
-- kind: routine information
CREATE TABLE t_t52 (
  line_no INTEGER,
  "version" VARCHAR,
  "version_2" VARCHAR
);

-- T55: Emitting job history data to the timeline server is not enabled
-- kind: data block or file operation
CREATE TABLE t_t55 (
  line_no INTEGER
);

-- T56: loaded properties from <*>
-- kind: data block or file operation
CREATE TABLE t_t56 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T57: Scheduled snapshot period at <*> second(s).
-- kind: routine information
CREATE TABLE t_t57 (
  line_no INTEGER,
  "value" BIGINT
);

-- T58: MRAppMaster metrics system started
-- kind: connection opened or closed
CREATE TABLE t_t58 (
  line_no INTEGER
);

-- T59: Adding job token for <*> to jobTokenSecretManager
-- kind: configuration or state change
CREATE TABLE t_t59 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T60: Not uberizing job_<*> because: not enabled; too many maps; too much input;
-- kind: resource or capacity problem
CREATE TABLE t_t60 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T61: Input size for job <*> = <*>. Number of splits = <*>
-- kind: routine information
CREATE TABLE t_t61 (
  line_no INTEGER,
  "job_id" VARCHAR,
  "bytes" BIGINT,
  "count" BIGINT
);

-- T62: Number of reduces for job <*> = <*>
-- kind: routine information
CREATE TABLE t_t62 (
  line_no INTEGER,
  "job_id" VARCHAR,
  "value" BIGINT
);

-- T63: <*>Job Transitioned from NEW to INITED
-- kind: routine information
CREATE TABLE t_t63 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T64: MRAppMaster launching normal, non-uberized, multi-container job job_<*>.
-- kind: routine information
CREATE TABLE t_t64 (
  line_no INTEGER,
  "job_id" VARCHAR
);

-- T65: Adding protocol <*> to the server
-- kind: configuration or state change
CREATE TABLE t_t65 (
  line_no INTEGER,
  "version" VARCHAR
);

-- T66: Instantiated MRClientService at <*>:<*>
-- kind: routine information
CREATE TABLE t_t66 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" BIGINT
);

-- T67: Logging to org.slf4j.impl.Log4jLoggerAdapter(org.mortbay.log) via org.mortbay.log.Slf4jLog
-- kind: connection opened or closed
CREATE TABLE t_t67 (
  line_no INTEGER
);

-- T68: Http request log for http.requests.<*> is not defined
-- kind: routine information
CREATE TABLE t_t68 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T69: Added global filter '<*>' (class=<*>)
-- kind: configuration or state change
CREATE TABLE t_t69 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" VARCHAR
);

-- T70: Added filter AM_PROXY_FILTER (class=org.apache.hadoop.yarn.server.webproxy.amfilter.AmIpFilter) to context mapreduce
-- kind: configuration or state change
CREATE TABLE t_t70 (
  line_no INTEGER
);

-- T71: Added filter AM_PROXY_FILTER (class=org.apache.hadoop.yarn.server.webproxy.amfilter.AmIpFilter) to context static
-- kind: configuration or state change
CREATE TABLE t_t71 (
  line_no INTEGER
);

-- T72: Jetty bound to port <*>
-- kind: connection opened or closed
CREATE TABLE t_t72 (
  line_no INTEGER,
  "port" INTEGER
);

-- T73: jetty-<*>
-- kind: routine information
CREATE TABLE t_t73 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T74: Extract jar:file:<*>!/webapps/mapreduce to <*>
-- kind: data block or file operation
CREATE TABLE t_t74 (
  line_no INTEGER,
  "path" VARCHAR,
  "user" VARCHAR
);

-- T75: Started HttpServer2$SelectChannelConnectorWithSafeStartup@0.0.0.0:<*>
-- kind: connection opened or closed
CREATE TABLE t_t75 (
  line_no INTEGER,
  "value" BIGINT
);

-- T76: Web app /mapreduce started at <*>
-- kind: connection opened or closed
CREATE TABLE t_t76 (
  line_no INTEGER,
  "value" BIGINT
);

-- T77: Registered webapp guice modules
-- kind: routine information
CREATE TABLE t_t77 (
  line_no INTEGER
);

-- T78: JOB_CREATE job_<*>
-- kind: routine information
CREATE TABLE t_t78 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T79: nodeBlacklistingEnabled:<*>
-- kind: configuration or state change
CREATE TABLE t_t79 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T80: maxTaskFailuresPerNode is <*>
-- kind: resource or capacity problem
CREATE TABLE t_t80 (
  line_no INTEGER,
  "value" BIGINT
);

-- T81: blacklistDisablePercent is <*>
-- kind: configuration or state change
CREATE TABLE t_t81 (
  line_no INTEGER,
  "value" BIGINT
);

-- T82: Connecting to ResourceManager at <*>:<*>
-- kind: connection opened or closed
CREATE TABLE t_t82 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" BIGINT
);

-- T83: maxContainerCapability: <memory:<*>, vCores:<*>>
-- kind: resource or capacity problem
CREATE TABLE t_t83 (
  line_no INTEGER,
  "value" BIGINT,
  "value_2" BIGINT
);

-- T84: queue: default
-- kind: routine information
CREATE TABLE t_t84 (
  line_no INTEGER
);

-- T85: Upper limit on the thread pool size is <*>
-- kind: routine information
CREATE TABLE t_t85 (
  line_no INTEGER,
  "value" BIGINT
);

-- T86: yarn.client.max-cached-nodemanagers-proxies : <*>
-- kind: resource or capacity problem
CREATE TABLE t_t86 (
  line_no INTEGER,
  "value" BIGINT
);

-- T87: <*>Job Transitioned from INITED to SETUP
-- kind: routine information
CREATE TABLE t_t87 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T88: Processing the event EventType: JOB_SETUP
-- kind: routine information
CREATE TABLE t_t88 (
  line_no INTEGER
);

-- T89: job_<*>Job Transitioned from SETUP to RUNNING
-- kind: configuration or state change
CREATE TABLE t_t89 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T90: mapResourceRequest:<memory:<*>, vCores:<*>>
-- kind: resource or capacity problem
CREATE TABLE t_t90 (
  line_no INTEGER,
  "bytes" BIGINT,
  "value" BIGINT
);

-- T91: Event Writer setup for JobId: job_<*>, File: hdfs://msra-sa-41:9000/tmp/hadoop-yarn/staging/msrabi/.staging/job_<*>/job_<*>_1.jhist
-- kind: routine information
CREATE TABLE t_t91 (
  line_no INTEGER,
  "job_id" VARCHAR,
  "job_id_2" VARCHAR,
  "job_id_3" VARCHAR
);

-- T92: reduceResourceRequest:<memory:<*>, vCores:<*>>
-- kind: resource or capacity problem
CREATE TABLE t_t92 (
  line_no INTEGER,
  "value" BIGINT,
  "value_2" BIGINT
);

-- T93: The job-jar file on the remote FS is hdfs://<*>:<*>/<*>/<*>/<*>/<*>/job_<*>/job.jar
-- kind: routine information
CREATE TABLE t_t93 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" BIGINT,
  "value_3" VARCHAR,
  "value_4" VARCHAR,
  "value_5" VARCHAR,
  "value_6" VARCHAR,
  "value_7" VARCHAR
);

-- T94: The job-conf file on the remote FS is /tmp/hadoop-yarn/staging/<*>/.staging/job_<*>/job.xml
-- kind: routine information
CREATE TABLE t_t94 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" VARCHAR
);

-- T95: Adding #0 tokens and #1 secret keys for NM use for launching container
-- kind: routine information
CREATE TABLE t_t95 (
  line_no INTEGER
);

-- T96: Size of containertokens_dob is <*>
-- kind: data block or file operation
CREATE TABLE t_t96 (
  line_no INTEGER,
  "value" BIGINT
);

-- T97: Putting shuffle token in serviceData
-- kind: data block or file operation
CREATE TABLE t_t97 (
  line_no INTEGER
);

-- T98: Cannot assign container Container: [ContainerId: <*>, NodeId: <*>:<*>, NodeHttpAddress: <*>:<*>, Resource: <memory:<*>, vCores:<*>>, Priority: <*>, Token: Token { kind: ContainerToken, service: <*>:<*> }, ] for a map as either container memory less than required <memory:<*>, vCores:<*>> or no pending map tasks - maps.isEmpty=<*>
-- kind: resource or capacity problem
CREATE TABLE t_t98 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" VARCHAR,
  "value_3" BIGINT,
  "value_4" VARCHAR,
  "value_5" BIGINT,
  "bytes" BIGINT,
  "value_6" BIGINT,
  "value_7" BIGINT,
  "ip" VARCHAR,
  "value_8" BIGINT,
  "bytes_2" BIGINT,
  "value_9" BIGINT,
  "value_10" VARCHAR
);

-- T99: Container complete event for unknown container id <*>
-- kind: connection opened or closed
CREATE TABLE t_t99 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T100: Done acknowledgement from <*>
-- kind: connection opened or closed
CREATE TABLE t_t100 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T101: <*> TaskAttempt Transitioned from RUNNING to SUCCESS_CONTAINER_CLEANUP
-- kind: authentication success
CREATE TABLE t_t101 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T102: <*> TaskAttempt Transitioned from SUCCESS_CONTAINER_CLEANUP to SUCCEEDED
-- kind: authentication success
CREATE TABLE t_t102 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T103: Task succeeded with attempt <*>
-- kind: routine information
CREATE TABLE t_t103 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T104: <*> Task Transitioned from RUNNING to SUCCEEDED
-- kind: authentication success
CREATE TABLE t_t104 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T105: Num completed Tasks: <*>
-- kind: routine information
CREATE TABLE t_t105 (
  line_no INTEGER,
  "value" BIGINT
);

-- T106: Reduce slow start threshold reached. Scheduling reduces.
-- kind: resource or capacity problem
CREATE TABLE t_t106 (
  line_no INTEGER
);

-- T107: All maps assigned. Ramping up all remaining reduces:<*>
-- kind: configuration or state change
CREATE TABLE t_t107 (
  line_no INTEGER,
  "value" BIGINT
);

-- T108: DefaultSpeculator.addSpeculativeAttempt -- we are speculating <*>
-- kind: routine information
CREATE TABLE t_t108 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T109: We launched <*> speculations. Sleeping <*> milliseconds.
-- kind: routine information
CREATE TABLE t_t109 (
  line_no INTEGER,
  "value" BIGINT,
  "value_2" BIGINT
);

-- T110: Scheduling a redundant attempt for task <*>
-- kind: routine information
CREATE TABLE t_t110 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T111: Diagnostics report from <*>: Container killed by the ApplicationMaster.
-- kind: exception or crash
CREATE TABLE t_t111 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T112: Slow ReadProcessor read fields took <*>ms (threshold=<*>ms); ack: seqno: <*> status: SUCCESS status: ERROR downstreamAckTimeNanos: <*>, targets: [<*>:<*>, <*>:<*>]
-- kind: network or connection error
CREATE TABLE t_t112 (
  line_no INTEGER,
  "value" BIGINT,
  "value_2" BIGINT,
  "value_3" BIGINT,
  "value_4" BIGINT,
  "ip" VARCHAR,
  "value_5" BIGINT,
  "ip_2" VARCHAR,
  "value_6" BIGINT
);

-- T113: DFSOutputStream ResponseProcessor exception for block BP-<*>:<*>
-- kind: exception or crash
CREATE TABLE t_t113 (
  line_no INTEGER,
  "value" VARCHAR,
  "value_2" VARCHAR
);

-- T114: Error Recovery for block <*>:<*> in pipeline <*>:<*>, <*>:<*>: bad datanode <*>:<*>
-- kind: data block or file operation
CREATE TABLE t_t114 (
  line_no INTEGER,
  "value" VARCHAR,
  "block_id" VARCHAR,
  "ip" VARCHAR,
  "value_2" BIGINT,
  "ip_2" VARCHAR,
  "value_3" BIGINT,
  "ip_3" VARCHAR,
  "value_4" BIGINT
);

-- T115: DataStreamer Exception
-- kind: exception or crash
CREATE TABLE t_t115 (
  line_no INTEGER
);

-- T116: Error writing History Event: org.apache.hadoop.mapreduce.jobhistory.TaskAttemptUnsuccessfulCompletionEvent@<*>
-- kind: exception or crash
CREATE TABLE t_t116 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T117: Thread Thread[<*>] threw an Exception.
-- kind: exception or crash
CREATE TABLE t_t117 (
  line_no INTEGER,
  "value" VARCHAR
);

-- T118: adding path spec: /ws/*
-- kind: configuration or state change
CREATE TABLE t_t118 (
  line_no INTEGER
);
