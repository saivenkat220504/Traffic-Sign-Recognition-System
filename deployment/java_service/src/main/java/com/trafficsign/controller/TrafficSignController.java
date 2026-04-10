package com.trafficsign.controller;

import com.trafficsign.model.PredictionResponse;
import com.trafficsign.service.PredictionService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

@RestController
@RequestMapping("/api/traffic-signs")
@CrossOrigin(origins = "*")
public class TrafficSignController {

    @Autowired
    private PredictionService predictionService;

    @PostMapping(value = "/recognize", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public ResponseEntity<PredictionResponse> recognize(
            @RequestParam("image") MultipartFile image) {
        try {
            PredictionResponse result = predictionService.predict(image);
            return ResponseEntity.ok(result);
        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(new PredictionResponse(e.getMessage()));
        }
    }

    @GetMapping("/health")
    public ResponseEntity<String> health() {
        return ResponseEntity.ok(predictionService.healthCheck());
    }
}