package com.vesit.placement_intel.service;

import com.vesit.placement_intel.dto.QueryRequest;
import com.vesit.placement_intel.dto.QueryResponse;
import com.vesit.placement_intel.model.QueryLog;
import com.vesit.placement_intel.repository.QueryLogRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import java.util.List;
import java.util.Map;

@Service
@RequiredArgsConstructor
@Slf4j
public class QueryService {

    private final PythonInferenceClient pythonClient;
    private final QueryLogRepository queryLogRepository;

    public QueryResponse query(QueryRequest request) {
        long start = System.currentTimeMillis();

        log.debug("Query received: '{}' | company={}", request.question(), request.company());

        Map<String, Object> pythonResponse = pythonClient.query(request);

        long elapsed = System.currentTimeMillis() - start;

        String answer = (String) pythonResponse.get("answer");
        List<Map<String, Object>> sources = (List<Map<String, Object>>) pythonResponse.get("sources");

        // Persist to query history
        QueryLog log_entry = new QueryLog();
        log_entry.setQuestion(request.question());
        log_entry.setCompanyFilter(request.company());
        log_entry.setAnswer(answer);
        log_entry.setSourceCount(sources != null ? sources.size() : 0);
        log_entry.setResponseTimeMs(elapsed);
        queryLogRepository.save(log_entry);

        log.debug("Query completed in {}ms", elapsed);

        return new QueryResponse(answer, sources, elapsed);
    }

    public List<QueryLog> getRecentQueries() {
        return queryLogRepository.findTop10ByOrderByCreatedAtDesc();
    }

    public List<Object[]> getTopQueriedCompanies() {
        return queryLogRepository.findTopQueriedCompanies();
    }
}