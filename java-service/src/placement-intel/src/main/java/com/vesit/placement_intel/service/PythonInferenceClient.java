package com.vesit.placement_intel.service;

import com.vesit.placement_intel.dto.QueryRequest;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.cache.annotation.Cacheable;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;
import java.util.Map;

@Service
public class PythonInferenceClient {

    private final RestClient restClient;

    public PythonInferenceClient(@Value("${python.service.url}") String baseUrl) {
        this.restClient = RestClient.builder()
            .baseUrl(baseUrl)
            .defaultHeader("Content-Type", "application/json")
            .build();
    }

    @Cacheable(value = "queryCache", key = "#request.question + '-' + #request.company")
    public Map<String, Object> query(QueryRequest request) {
        Map<String, Object> body = Map.of(
            "question", request.question(),
            "company",  request.company() != null ? request.company() : "",
            "top_k",    request.topK()    != null ? request.topK()    : 5
        );

        return restClient.post()
            .uri("/query")
            .body(body)
            .retrieve()
            .body(Map.class);
    }

    public boolean isHealthy() {
        try {
            Map result = restClient.get()
                .uri("/health")
                .retrieve()
                .body(Map.class);
            return "ok".equals(result.get("status"));
        } catch (Exception e) {
            return false;
        }
    }
}