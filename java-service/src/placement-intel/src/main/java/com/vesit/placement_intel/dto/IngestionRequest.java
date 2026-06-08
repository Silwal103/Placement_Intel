package com.vesit.placement_intel.dto;

import jakarta.validation.constraints.NotBlank;

public record IngestionRequest(
    @NotBlank
    String driveUrl,  // Google Drive folder URL
    String triggeredBy
) {}
