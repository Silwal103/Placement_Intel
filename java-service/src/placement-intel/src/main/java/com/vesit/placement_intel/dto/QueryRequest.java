package com.vesit.placement_intel.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public record QueryRequest(
    @NotBlank(message = "Question cannot be empty")
    @Size(max = 500, message = "Question too long")
    String question,
    
    String company,  // optional filter
    
    Integer topK     // optional, defaults handled in service
) {}