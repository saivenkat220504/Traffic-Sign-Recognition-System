package com.trafficsign.model;

import java.util.List;

public class PredictionResponse {
    private int classId;
    private String className;
    private double confidence;
    private double latencyMs;
    private List<TopPrediction> top5;
    private String error;

    public PredictionResponse() {}
    public PredictionResponse(String error) { this.error = error; }

    // Getters & Setters
    public int getClassId()               { return classId; }
    public void setClassId(int v)         { this.classId = v; }
    public String getClassName()          { return className; }
    public void setClassName(String v)    { this.className = v; }
    public double getConfidence()         { return confidence; }
    public void setConfidence(double v)   { this.confidence = v; }
    public double getLatencyMs()          { return latencyMs; }
    public void setLatencyMs(double v)    { this.latencyMs = v; }
    public List<TopPrediction> getTop5()  { return top5; }
    public void setTop5(List<TopPrediction> v) { this.top5 = v; }
    public String getError()              { return error; }
    public void setError(String v)        { this.error = v; }

    public static class TopPrediction {
        public int classId;
        public String className;
        public double confidence;
    }
}
