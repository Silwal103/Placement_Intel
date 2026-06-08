package com.vesit.placement_intel.dto;

import java.util.List;
import java.util.Map;

public record QueryResponse(
    String answer,
    List<Map<String, Object>> sources,
    long responseTimeMs  // we'll add latency tracking
) {}