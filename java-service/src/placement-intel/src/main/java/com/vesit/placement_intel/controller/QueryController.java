package com.vesit.placement_intel.controller;


import com.vesit.placement_intel.dto.QueryRequest;
import com.vesit.placement_intel.dto.QueryResponse;
import com.vesit.placement_intel.service.PythonInferenceClient;
import com.vesit.placement_intel.service.QueryService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import java.util.Map;

@RestController
@RequestMapping("/api/v1")
@CrossOrigin(origins = "http://localhost:3000")
@RequiredArgsConstructor
public class QueryController {

    private final QueryService queryService;
    private final PythonInferenceClient pythonClient;

    @PostMapping("/query")
    public ResponseEntity<QueryResponse> query(@Valid @RequestBody QueryRequest request) {
        return ResponseEntity.ok(queryService.query(request));
    }

    @GetMapping("/health")
    public ResponseEntity<Map<String, Object>> health() {
        boolean pythonUp = pythonClient.isHealthy();
        return ResponseEntity.ok(Map.of(
            "java_service", "ok",
            "python_service", pythonUp ? "ok" : "unreachable",
            "status", pythonUp ? "healthy" : "degraded"
        ));
    }

    @GetMapping("/queries/recent")
    public ResponseEntity<?> recentQueries() {
        return ResponseEntity.ok(queryService.getRecentQueries());
    }

    @GetMapping("/queries/top-companies")
    public ResponseEntity<?> topCompanies() {
        return ResponseEntity.ok(queryService.getTopQueriedCompanies());
    }
}