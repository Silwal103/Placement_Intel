package com.vesit.placement_intel.repository;

import com.vesit.placement_intel.model.QueryLog;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import java.util.List;

public interface QueryLogRepository extends JpaRepository<QueryLog, Long> {

    // Most queried companies — useful for the analytics page
    @Query("SELECT q.companyFilter, COUNT(q) as cnt FROM QueryLog q " +
           "WHERE q.companyFilter IS NOT NULL " +
           "GROUP BY q.companyFilter ORDER BY cnt DESC")
    List<Object[]> findTopQueriedCompanies();

    List<QueryLog> findTop10ByOrderByCreatedAtDesc();
}