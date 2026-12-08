# Tests to write
#
# low job acquires → high job's request returns False → low job's effectivePriority equals the high job's;
# low job releases → its effectivePriority is back to basePriority, and the high job is in the returned list;
# releasing a lock the job doesn't own raises an error (pytest.raises).